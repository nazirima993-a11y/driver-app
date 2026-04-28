import streamlit as st
import supabase
from datetime import datetime, timedelta

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
supabase = supabase.create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="Driver App", layout="centered")

if "page" not in st.session_state:
    st.session_state.page = "login"
if "user_phone" not in st.session_state:
    st.session_state.user_phone = ""
if "user_role" not in st.session_state:
    st.session_state.user_role = ""

# Login Page
if st.session_state.page == "login":
    st.title("🚗 Driver Login")
    phone = st.text_input("Masukkan No Telefon", placeholder="0123456789")
    role = st.selectbox("Role", ["driver", "customer"])
    if st.button("Login"):
        if phone:
            user = supabase.table("users").select("*").eq("phone", phone).execute()
            if not user.data:
                supabase.table("users").insert({"phone": phone, "role": role}).execute()
            st.session_state.user_phone = phone
            st.session_state.user_role = role
            st.session_state.page = "dashboard"
            st.rerun()

# Dashboard Page
elif st.session_state.page == "dashboard":
    st.title(f"Dashboard - {st.session_state.user_role.title()}")
    if st.session_state.user_role == "customer":
        st.subheader("Create Job")
        pickup = st.text_input("Pickup Location")
        drop = st.text_input("Drop Location")
        kenderaan = st.selectbox("Kenderaan", ["Motor", "Kereta", "Van"])
        jarak = st.number_input("Jarak (KM)", min_value=1.0, step=0.5)
        harga = jarak * 2.5
        komisen = harga * 0.2
        st.info(f"*Harga: RM {harga:.2f}* | *Komisen 20%: RM {komisen:.2f}*")
        if st.button("Create Job"):
            supabase.table("jobs").insert({
                "customer_id": st.session_state.user_phone,
                "pickup_penuh": pickup, "pickup_ringkas": pickup[:20],
                "drop_penuh": drop, "drop_ringkas": drop[:20],
                "kenderaan": kenderaan, "jarak_km": jarak,
                "harga": harga, "komisen_20": komisen,
                "payment_method": "cash", "payment_status": "pending",
                "deadline_timestamp": (datetime.now() + timedelta(minutes=1)).isoformat(),
                "status": "pending"
            }).execute()
            st.success("Job created! Driver akan terima dalam 1 minit.")
    else: # Driver
        st.subheader("Available Jobs")
        jobs = supabase.table("jobs").select("*").eq("status", "pending").execute()
        if not jobs.data:
            st.info("Tiada job available sekarang.")
        for job in jobs.data:
            with st.container(border=True):
                st.write(f"*{job['pickup_ringkas']} → {job['drop_ringkas']}*")
                st.write(f"Kenderaan: {job['kenderaan']} | Jarak: {job['jarak_km']}KM")
                st.write(f"*Harga: RM {job['harga']:.2f}*")
                if st.button(f"Accept Job {job['id'][:8]}", key=job['id']):
                    supabase.table("jobs").update({"driver_id": st.session_state.user_phone, "status": "accepted"}).eq("id", job["id"]).execute()
                    st.success("Job accepted!")
                    st.rerun()
    if st.button("Logout"):
        st.session_state.page = "login"
        st.rerun()
