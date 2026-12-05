from base64 import b64encode
from pathlib import Path
from time import monotonic
from hashlib import sha256
import streamlit as st
import requests
import urllib.parse
import qrcode
import pandas as pd
import os
from io import BytesIO
from datetime import datetime

# =========================
# GOBENG V12 PRO
# =========================

NAMA_BENGKEL = "Jasund Motor"
ALAMAT_BENGKEL = "Kp Caringin RT/RW 005/005, Sukasari, Karangtengah, Cianjur - Jawa Barat"
JAM_OPERASIONAL = "07.00 - 20.00 WIB"

NO_WA_BENGKEL = "628562287257"
NO_TELP_BENGKEL = "08562287257"

GOOGLE_MAPS_LINK = "https://maps.app.goo.gl/YrMm3yYtWb6dV8ET8"
LINK_GOBENG = "https://gobeng.streamlit.app"

BANNER_FILE = "banner_gobeng.png.png"
ORDER_FILE = "orders_gobeng.csv"

TELEGRAM_BOT_TOKEN = "8742663611:AAE4hrUYrM8gagxr9qQCPd2N71TH9czF3tY"
TELEGRAM_CHAT_ID = "8951538688"

STATUS_LIST = ["Menunggu", "Diproses", "Menuju Lokasi", "Sedang Dikerjakan", "Selesai"]


def kirim_telegram(pesan):
    if TELEGRAM_BOT_TOKEN == "ISI_TOKEN_TELEGRAM_KAMU":
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": pesan,
        "parse_mode": "HTML"
    }

    try:
        requests.post(url, data=data, timeout=10)
    except Exception:
        pass


def kirim_foto_telegram(foto, caption):
    if TELEGRAM_BOT_TOKEN == "ISI_TOKEN_TELEGRAM_KAMU":
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"

    try:
        foto.seek(0)
        files = {"photo": foto}
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "caption": caption,
            "parse_mode": "HTML"
        }
        requests.post(url, data=data, files=files, timeout=15)
    except Exception:
        pass


def baca_order():
    kolom = ["order_id", "waktu", "nama", "lokasi", "keluhan", "status", "rating"]

    if os.path.exists(ORDER_FILE):
        data = pd.read_csv(ORDER_FILE)

        for k in kolom:
            if k not in data.columns:
                if k == "order_id":
                    data[k] = [f"GOB-{i+1:04d}" for i in range(len(data))]
                elif k == "status":
                    data[k] = "Menunggu"
                elif k == "rating":
                    data[k] = "-"
                else:
                    data[k] = "-"

        data = data[kolom]
        data.to_csv(ORDER_FILE, index=False)
        return data

    return pd.DataFrame(columns=kolom)


def nomor_order_baru():
    data = baca_order()
    nomor = len(data) + 1
    return f"GOB-{nomor:04d}"


def simpan_order(nama, lokasi, keluhan):
    data = baca_order()

    order_id = nomor_order_baru()
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    data_baru = pd.DataFrame([{
        "order_id": order_id,
        "waktu": waktu,
        "nama": nama,
        "lokasi": lokasi,
        "keluhan": keluhan,
        "status": "Menunggu",
        "rating": "-"
    }])

    data = pd.concat([data, data_baru], ignore_index=True)
    data.to_csv(ORDER_FILE, index=False)

    return order_id, waktu


def update_status_order(order_id, status_baru):
    data = baca_order()

    if not data.empty:
        data.loc[data["order_id"] == order_id, "status"] = status_baru
        data.to_csv(ORDER_FILE, index=False)


def buat_link_wa(nama, lokasi, keluhan, order_id):
    pesan = f"""Halo {NAMA_BENGKEL}, saya butuh bantuan dari GOBENG.

Nomor Order: {order_id}
Nama: {nama}
Lokasi/Patokan: {lokasi}
Keluhan: {keluhan}

Mohon segera dibantu."""
    return f"https://wa.me/{NO_WA_BENGKEL}?text={urllib.parse.quote(pesan)}"


def buat_qr(link):
    qr = qrcode.QRCode(version=2, box_size=10, border=4)
    qr.add_data(link)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


IKON = {
    "wrench": 'M14.7 6.3a4 4 0 0 0-5.3 5.3L3 18l3 3 6.4-6.4a4 4 0 0 0 5.3-5.3l-3 3-3-3z',
    "pin": 'M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 0 1 16 0z M15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0z',
    "star": 'm12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z',
    "user": 'M13 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0z M2 21v-2a5 5 0 0 1 5-5h4 M19 12v8m-4-4h8',
    "phone": 'm7 3 4 5-3 3a15 15 0 0 0 5 5l3-3 5 4-2 4C10 21 3 14 3 5z',
    "chat": 'M21 11a9 9 0 0 1-13 8l-5 2 1.5-5A9 9 0 1 1 21 11z M8 7c0 5 3 8 8 8l1-2-3-1-1 1-3-3 1-1-1-3z',
    "clock": 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z M12 6v6l4 2',
    "send": 'm3 10 18-7-7 18-3-8-8-3zm8 3 10-10',
    "camera": 'M3 7h4l2-3h6l2 3h4v13H3z M16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0z',
    "motor": 'M8 17a3 3 0 1 1-6 0 3 3 0 0 1 6 0z M22 17a3 3 0 1 1-6 0 3 3 0 0 1 6 0z M5 17l4-7h5l5 7-3-10h-3 M9 10l3 7H5',
    "tire": 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0z M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0z M6 6l2 2m8 8 2 2m0-12-2 2m-8 8-2 2',
    "battery": 'M2 7h20v13H2z M6 7V4h3v3m6 0V4h3v3 M5 13h5m-2.5-2.5v5M15 13h4',
    "engine": 'M6 8h12l3 3v7H9l-3-3z M3 11v5m0-2h3m4-9h7m-3 0v3m7 5h2',
}


def ikon(nama, warna="#e7edf5"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 24 24" '
            f'fill="none" stroke="{warna}" stroke-width="1.65" stroke-linecap="round" '
            f'stroke-linejoin="round"><path d="{IKON[nama]}"/></svg>')


def judul_panel(judul, simbol):
    st.markdown(f'<h2 class="gobeng-panel-title"><span>{ikon(simbol, "#33240e")}</span>{judul}</h2>',
                unsafe_allow_html=True)


st.set_page_config(page_title="GOBENG · Jasund Motor", page_icon="🔧", layout="wide")
root = Path(__file__).resolve().parent
warna_ikon = {nama: "#e7edf5" for nama in IKON}
warna_ikon.update(chat="#25d366", pin="#79c4ff", send="#30220e")
aturan_ikon = "".join(
    f'--ikon-{nama}:url("data:image/svg+xml;base64,{b64encode(ikon(nama, warna).encode()).decode()}");'
    for nama, warna in warna_ikon.items()
)
st.markdown(f"<style>{(root / 'gobeng.css').read_text(encoding='utf-8')}:root{{{aturan_ikon}}}</style>",
            unsafe_allow_html=True)

banner = root / BANNER_FILE
gambar = ""
if banner.is_file():
    data_banner = b64encode(banner.read_bytes()).decode("ascii")
    gambar = f'<img src="data:image/png;base64,{data_banner}" alt="Banner GOBENG Jasund Motor">'

st.markdown(f"""
<section class="gobeng-hero">
    <div class="gobeng-intro">
        <p class="gobeng-brand">GOBENG <span>Jasund Motor</span></p>
        <h1>Bengkel Panggilan</h1>
        <p>Motor mogok, ban bocor, atau aki bermasalah? Minta bantuan dari lokasi Akang.</p>
    </div>
    {gambar}
</section>
""", unsafe_allow_html=True)

bantuan, layanan, rating_tab, admin = st.tabs(["Minta Bantuan", "Layanan & Lokasi", "Beri Rating", "Admin"])


def kontak_bengkel():
    judul_panel("Hubungi Bengkel", "phone")
    st.markdown(f'<p class="gobeng-hours">{ikon("clock")} {NAMA_BENGKEL} · {JAM_OPERASIONAL}</p>', unsafe_allow_html=True)
    pesan = urllib.parse.quote("Halo GOBENG, saya butuh bantuan bengkel.")
    st.link_button("WhatsApp Jasund Motor", f"https://wa.me/{NO_WA_BENGKEL}?text={pesan}", use_container_width=True)
    st.link_button("Telepon Bengkel", f"tel:{NO_TELP_BENGKEL}", use_container_width=True)
    st.link_button("Buka Google Maps", GOOGLE_MAPS_LINK, use_container_width=True)


with bantuan:
    formulir, kontak = st.columns([62, 38], gap="medium")
    with formulir, st.container(border=True, key="form-bantuan"):
        judul_panel("Form Bantuan", "wrench")

        nama_kolom, lokasi_kolom = st.columns(2)
        nama = nama_kolom.text_input("Nama pelanggan", placeholder="Masukkan nama pelanggan", key="nama-pelanggan")
        lokasi = lokasi_kolom.text_input("Lokasi motor mogok / patokan", placeholder="Contoh: Depan Indomaret", key="lokasi-pelanggan")

        keluhan = st.selectbox(
            "Keluhan kendaraan",
            [
                "Motor mogok",
                "Ban kempes / bocor",
                "Aki tekor / soak",
                "Mesin susah hidup",
                "Butuh servis ringan",
                "Lainnya"
            ],
            placeholder="Pilih keluhan kendaraan", key="keluhan-pelanggan"
        )

        with st.expander("Catatan dan Foto (Opsional)"):
            catatan = st.text_area(
                "Catatan tambahan",
                placeholder="Contoh: dekat minimarket, depan masjid, pinggir jalan...",
                height=75
            )

            foto_kendaraan = st.file_uploader(
                "Upload foto kendaraan / lokasi jika ada",
                type=["jpg", "jpeg", "png"]
            )

        foto_hash = sha256(foto_kendaraan.getbuffer()).digest() if foto_kendaraan else None
        detail_order = (nama.strip(), lokasi.strip(), keluhan, catatan.strip(), foto_hash)
        terakhir = st.session_state.get("order_terakhir")
        baru_dikirim = terakhir and terakhir["detail"] == detail_order and monotonic() - terakhir["saat"] < 30
        if st.button("Minta Bantuan Sekarang", type="primary", use_container_width=True, key="kirim-bantuan"):
            if baru_dikirim:
                st.info("Permintaan yang sama sudah diterima.")
            elif not nama.strip() or not lokasi.strip():
                st.warning("Nama dan lokasi/patokan wajib diisi.")
            else:
                keluhan_lengkap = keluhan
                if catatan.strip():
                    keluhan_lengkap += f" - {catatan}"

                order_id, waktu = simpan_order(nama, lokasi, keluhan_lengkap)

                st.session_state["order_terakhir"] = {
                    "detail": detail_order, "saat": monotonic(), "id": order_id,
                    "link": buat_link_wa(nama, lokasi, keluhan_lengkap, order_id),
                }
                pesan_telegram = f"""
🚨 <b>ORDER BARU GOBENG V12</b>

🧾 Nomor Order: <b>{order_id}</b>
👤 Nama: {nama}
📍 Lokasi/Patokan: {lokasi}
🛠 Keluhan: {keluhan_lengkap}
📌 Status: Menunggu
⏰ Waktu: {waktu}

Segera cek pelanggan.
"""
                kirim_telegram(pesan_telegram)

                if foto_kendaraan is not None:
                    caption = f"""
📸 <b>FOTO ORDER GOBENG</b>

🧾 Nomor Order: {order_id}
👤 Nama: {nama}
📍 Lokasi: {lokasi}
🛠 Keluhan: {keluhan_lengkap}
"""
                    kirim_foto_telegram(foto_kendaraan, caption)

                st.rerun()

        terakhir = st.session_state.get("order_terakhir")
        if terakhir and terakhir["detail"] == detail_order:
            st.success(f"Order berhasil masuk. Nomor Order: {terakhir['id']}")
            st.link_button("Lanjut Chat WhatsApp Bengkel", terakhir["link"], use_container_width=True)

    with kontak, st.container(border=True, key="kontak-cepat"):
        kontak_bengkel()

with layanan:
    daftar, alamat = st.columns([62, 38], gap="medium")
    with daftar, st.container(border=True):
        judul_panel("Layanan Bengkel", "motor")
        kartu_layanan = (
            ("motor", "Bantuan motor mogok"), ("tire", "Ban kempes atau bocor"),
            ("wrench", "Servis ringan"), ("battery", "Cek aki"), ("engine", "Pemeriksaan mesin"),
        )
        kartu = "".join(f'<div>{ikon(simbol)}<span>{nama}</span></div>' for simbol, nama in kartu_layanan)
        st.markdown(f'<div class="gobeng-services">{kartu}</div>', unsafe_allow_html=True)
    with alamat, st.container(border=True):
        judul_panel("Info Bengkel", "pin")
        st.write(NAMA_BENGKEL)
        st.write(ALAMAT_BENGKEL)
        st.write(f"Jam operasional {JAM_OPERASIONAL}")
        st.link_button("Buka Google Maps", GOOGLE_MAPS_LINK, use_container_width=True)

with rating_tab, st.container(border=True, key="form-rating"):
    judul_panel("Rating Pelayanan", "star")

    rating_nama = st.text_input("Nama untuk rating")
    rating = st.slider("Beri rating pelayanan Jasund Motor", 1, 5, 5)
    rating_pesan = st.text_area("Komentar / testimoni", placeholder="Contoh: Pelayanan cepat, motor langsung hidup...")

    if st.button("Kirim Rating", type="primary"):
        if rating_nama.strip() == "":
            st.warning("Nama wajib diisi.")
        else:
            waktu = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

            pesan_rating = f"""
⭐ <b>RATING BARU GOBENG</b>

👤 Nama: {rating_nama}
⭐ Rating: {rating}/5
💬 Komentar: {rating_pesan if rating_pesan.strip() else "-"}
⏰ Waktu: {waktu}
"""
            kirim_telegram(pesan_rating)
            st.success("Terima kasih, rating berhasil dikirim.")

with admin:
    password = st.text_input("Password Admin", type="password")

    if password == "admin123":
        tab1, tab2, tab3, tab4 = st.tabs([
            "📋 Order Masuk",
            "🔄 Ubah Status",
            "📊 Statistik",
            "📱 QR Code"
        ])

        with tab1:
            st.markdown("### 📋 Order Masuk")
            data = baca_order()

            if data.empty:
                st.info("Belum ada order.")
            else:
                st.dataframe(
                    data.sort_values(by="waktu", ascending=False),
                    use_container_width=True
                )

                csv = data.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "⬇️ Download Order CSV",
                    data=csv,
                    file_name="order_gobeng_v12.csv",
                    mime="text/csv"
                )

        with tab2:
            st.markdown("### 🔄 Ubah Status Order")
            data = baca_order()

            if data.empty:
                st.info("Belum ada order untuk diubah.")
            else:
                daftar_order = data["order_id"].tolist()

                pilih_order = st.selectbox("Pilih Nomor Order", daftar_order)

                detail = data[data["order_id"] == pilih_order].iloc[0]

                st.markdown(f"""
                <div class="status-box">
                    <b>Nomor Order:</b> {detail["order_id"]}<br>
                    <b>Nama:</b> {detail["nama"]}<br>
                    <b>Lokasi:</b> {detail["lokasi"]}<br>
                    <b>Keluhan:</b> {detail["keluhan"]}<br>
                    <b>Status Sekarang:</b> <span class="gobeng-status">{detail["status"]}</span>
                </div>
                """, unsafe_allow_html=True)

                status_baru = st.selectbox(
                    "Pilih Status Baru",
                    STATUS_LIST,
                    index=STATUS_LIST.index(detail["status"]) if detail["status"] in STATUS_LIST else 0
                )

                if st.button("✅ SIMPAN STATUS ORDER"):
                    update_status_order(pilih_order, status_baru)

                    pesan_status = f"""
🔄 <b>STATUS ORDER GOBENG DIPERBARUI</b>

🧾 Nomor Order: {pilih_order}
👤 Nama: {detail["nama"]}
📍 Lokasi: {detail["lokasi"]}
🛠 Keluhan: {detail["keluhan"]}
📌 Status Baru: <b>{status_baru}</b>
⏰ Waktu Update: {datetime.now().strftime("%d-%m-%Y %H:%M:%S")}
"""
                    kirim_telegram(pesan_status)

                    st.success(f"Status {pilih_order} berhasil diubah menjadi {status_baru}.")
                    st.rerun()

        with tab3:
            st.markdown("### 📊 Statistik")
            data = baca_order()

            total = len(data)
            menunggu = len(data[data["status"] == "Menunggu"]) if not data.empty else 0
            diproses = len(data[data["status"] == "Diproses"]) if not data.empty else 0
            menuju = len(data[data["status"] == "Menuju Lokasi"]) if not data.empty else 0
            selesai = len(data[data["status"] == "Selesai"]) if not data.empty else 0

            col1, col2 = st.columns(2)
            col1.metric("Total Order", total)
            col2.metric("Menunggu", menunggu)

            col3, col4 = st.columns(2)
            col3.metric("Diproses/Menuju", diproses + menuju)
            col4.metric("Selesai", selesai)

            if not data.empty:
                st.markdown("### Ringkasan Status")
                ringkasan = data["status"].value_counts().reset_index()
                ringkasan.columns = ["Status", "Jumlah"]
                st.dataframe(ringkasan, use_container_width=True)

        with tab4:
            st.markdown("### 📱 QR Code GOBENG")
            qr_img = buat_qr(LINK_GOBENG)
            st.image(qr_img, width=200)

            st.download_button(
                "⬇️ Download QR Code",
                data=qr_img,
                file_name="qr_gobeng_v12.png",
                mime="image/png"
            )

    elif password:
        st.error("Password salah.")
