import streamlit as st
import json
import os
import pandas as pd
import hashlib

FILE_JSON = "uang.json"
PASSWORD = "12345"   # <-- ganti password kamu di sini

# ======================
# UTILITAS
# ======================
def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def load_data():
    if not os.path.exists(FILE_JSON):
        with open(FILE_JSON, "w") as f:
            json.dump({
                "password": hash_password(PASSWORD),
                "transfer": []
            }, f, indent=4)
    with open(FILE_JSON, "r") as f:
        return json.load(f)

def save_data(data):
    with open(FILE_JSON, "w") as f:
        json.dump(data, f, indent=4)

def update_status(t):
    if not t["pengeluaran"]:
        return "aktif"
    df = pd.DataFrame(t["pengeluaran"])
    return "arsip" if t["transfer"] - df["jumlah"].sum() <= 0 else "aktif"

# ======================
# STYLE
# ======================
st.markdown("""
<style>
.main {background-color:#f7f9fc;}
h1, h2, h3 {color:#2c3e50;}
</style>
""", unsafe_allow_html=True)

# ======================
# APP
# ======================
st.title("💰 Catatan Pengeluaran Pribadi")

data = load_data()

# LOGIN SEDERHANA
if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    p = st.text_input("Masukkan Password", type="password")

    if st.button("Masuk"):
        if hash_password(p) == data["password"]:
            st.session_state.login = True
            st.rerun()
        else:
            st.error("Password salah")

else:
    if st.button("Logout"):
        st.session_state.login = False
        st.rerun()

    # ======================
    # TAMBAH TRANSFER
    # ======================
    st.subheader("➕ Tambah Transfer")
    t = st.number_input("Jumlah Transfer (Rp)", min_value=0)

    if st.button("Simpan Transfer"):
        data["transfer"].append({
            "transfer": t,
            "status": "aktif",
            "pengeluaran": []
        })
        save_data(data)
        st.success("Transfer ditambahkan")

    # ======================
    # TAMBAH PENGELUARAN
    # ======================
    st.subheader("🧾 Tambah Pengeluaran")

    aktif = [x for x in data["transfer"] if update_status(x) == "aktif"]

    if aktif:
        idx = st.selectbox(
            "Pilih Transfer Aktif",
            range(len(aktif)),
            format_func=lambda i: f"Rp{aktif[i]['transfer']}"
        )

        ket = st.text_input("Keterangan")
        jml = st.number_input("Jumlah (Rp)", min_value=0)

        if st.button("Tambah"):
            aktif[idx]["pengeluaran"].append({
                "keterangan": ket,
                "jumlah": jml
            })
            aktif[idx]["status"] = update_status(aktif[idx])
            save_data(data)
            st.success("Pengeluaran dicatat")

    else:
        st.info("Tidak ada transfer aktif")

    # ======================
    # LAPORAN
    # ======================
    st.subheader("📊 Transfer Aktif")

    ada = False
    for t in data["transfer"]:
        t["status"] = update_status(t)

        if t["status"] == "aktif":
            ada = True
            st.markdown(f"### 💸 Rp{t['transfer']}")

            if t["pengeluaran"]:
                df = pd.DataFrame(t["pengeluaran"])
                total = df["jumlah"].sum()
                st.dataframe(df, use_container_width=True)
                st.write("**Sisa:** Rp", t["transfer"] - total)
            else:
                st.info("Belum ada pengeluaran")

    if not ada:
        st.warning("Semua transfer sudah habis")

    save_data(data)
