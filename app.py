
import pandas as pd
import streamlit as st

USE_DUMMY = False

if USE_DUMMY:
    #fungsi palsu, namanya sama persis dengan kesepakatan
    def hitung_bmi(berat_kg, tinggi_cm):
        return berat_kg / ((tinggi_cm / 100) ** 2)  # rumus BMI sebenarnya

    def kategori_bmi(bmi):
        if bmi < 18.5:
            return "kurus"
        elif bmi < 25:
            return "normal"
        elif bmi < 30:
            return "gemuk"
        return "obesitas"

    def hitung_bmr(berat_kg, tinggi_cm, usia, gender):
        return 1600  # angka asal

    def hitung_kalori_harian(bmr, aktivitas):
        return 2000  # angka asal

    def hitung_target_makro(kalori):
        return {"protein": 75, "karbo": 300, "lemak": 55}  # angka asal

    def muat_data(path):
        return None  # data asli belum dipakai

    def rekomendasi_menu(target_kalori, budget, data):
        return {
            "menu": [
                {"nama": "Nasi putih", "harga": 4000, "kalori": 200, "protein": 4},
                {"nama": "Telur rebus", "harga": 3000, "kalori": 78, "protein": 6},
                {"nama": "Sayur bayam", "harga": 3000, "kalori": 40, "protein": 3},
                {"nama": "Tempe goreng", "harga": 2000, "kalori": 120, "protein": 8},
            ],
            "total_harga": 12000,
            "total_kalori": 438,
            "pesan": "ok",
        }
else:
    from calculator import (
        hitung_bmi,
        kategori_bmi,
        hitung_bmr,
        hitung_kalori_harian,
        hitung_target_makro,
    )
    from recommender import muat_data, rekomendasi_menu

# 2. PENGATURAN HALAMAN
st.set_page_config(page_title="Kalkulator Gizi Anak Kos", layout="wide")

WARNA_BMI = {
    "kurus": "#3b82f6",     # biru
    "normal": "#22c55e",    # hijau
    "gemuk": "#f59e0b",     # oranye
    "obesitas": "#ef4444",  # merah
}

PILIHAN_AKTIVITAS = [
    "Sangat jarang olahraga",
    "Olahraga ringan (1-3x/minggu)",
    "Olahraga sedang (3-5x/minggu)",
    "Olahraga berat (6-7x/minggu)",
]
# 3. FUNGSI VALIDASI
def validasi_input(berat, tinggi, usia, budget):
    #mengembalikan daftar pesan error. Kalau kosong, berarti input aman.
    errors = []
    if berat <= 0:
        errors.append("Berat badan harus lebih dari 0 kg.")
    elif berat < 20 or berat > 300:
        errors.append("Berat badan tidak masuk akal (isi antara 20 sampai 300 kg).")

    if tinggi <= 0:
        errors.append("Tinggi badan harus lebih dari 0 cm.")
    elif tinggi < 100 or tinggi > 250:
        errors.append("Tinggi badan tidak masuk akal (isi antara 100 sampai 250 cm).")

    if usia <= 0:
        errors.append("Usia harus lebih dari 0 tahun.")
    elif usia < 10 or usia > 100:
        errors.append("Usia tidak masuk akal (isi antara 10 sampai 100 tahun).")

    if budget <= 0:
        errors.append("Budget harian harus lebih dari Rp 0.")
    elif budget < 10000:
        errors.append("Budget terlalu kecil (minimal Rp 10.000 per hari).")
    return errors


def rupiah(angka):
    """Ubah 12000 menjadi 'Rp 12.000'."""
    return "Rp " + f"{int(angka):,}".replace(",", ".")


# 4. JUDUL
st.title("Kalkulator Gizi Anak Kos")
st.write("Isi data dirimu di bawah, lalu klik tombol hitung.")

# 5. FORM INPUT
with st.form("form_input"):
    kol1, kol2 = st.columns(2)
    with kol1:
        berat = st.number_input("Berat badan (kg)", value=60.0, step=0.5)
        tinggi = st.number_input("Tinggi badan (cm)", value=170.0, step=0.5)
        usia = st.number_input("Usia (tahun)", value=20, step=1)
    with kol2:
        gender = st.selectbox("Jenis kelamin", ["laki-laki", "perempuan"])
        aktivitas = st.selectbox("Tingkat aktivitas", PILIHAN_AKTIVITAS)
        budget = st.number_input("Budget makan per hari (Rp)", value=30000, step=1000)

    tombol = st.form_submit_button("Hitung")
# 6. PROSES + OUTPUT
if tombol:
    errors = validasi_input(berat, tinggi, usia, budget)

    if errors:
        for pesan in errors:
            st.error(pesan)
    else:
        # hitung
        bmi = hitung_bmi(berat, tinggi)
        kategori = kategori_bmi(bmi)
        bmr = hitung_bmr(berat, tinggi, usia, gender)
        kalori = hitung_kalori_harian(bmr, aktivitas)
        makro = hitung_target_makro(kalori)

        data_makanan = muat_data("data/makanan.csv")
        hasil = rekomendasi_menu(kalori, budget, data_makanan)

        # bmi dan kebutuhan kalori
        st.subheader("Hasil Perhitungan")
        kol_a, kol_b = st.columns(2)

        with kol_a:
            warna = WARNA_BMI.get(kategori, "#6b7280")
            st.markdown(
                f"""
                <div style="background-color:{warna}; padding:20px;
                            border-radius:12px; color:white;">
                    <div style="font-size:16px;">BMI kamu</div>
                    <div style="font-size:40px; font-weight:bold;">{bmi:.1f}</div>
                    <div style="font-size:20px;">Kategori: {kategori}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with kol_b:
            st.metric("Kebutuhan kalori harian", f"{kalori:.0f} kkal")
            m1, m2, m3 = st.columns(3)
            m1.metric("Protein", f"{makro['protein']:.0f} g")
            m2.metric("Karbo", f"{makro['karbo']:.0f} g")
            m3.metric("Lemak", f"{makro['lemak']:.0f} g")

        # ---- pesan dari recommender (misal "budget tidak cukup") ----
        st.subheader("Rekomendasi Menu")
        if hasil["pesan"] and hasil["pesan"].lower() != "ok":
            st.warning(hasil["pesan"])

        # menu
        df_menu = pd.DataFrame(hasil["menu"])
        if df_menu.empty:
            st.info("Belum ada menu yang bisa direkomendasikan.")
        else:
            kolom_tampil = [k for k in ["nama", "harga", "kalori", "protein"] if k in df_menu.columns]
            st.dataframe(df_menu[kolom_tampil], use_container_width=True, hide_index=True)

        # sisa uang
        sisa = budget - hasil["total_harga"]
        terpakai = min(max(hasil["total_harga"] / budget, 0), 1)
        st.write(f"**Total harga menu:** {rupiah(hasil['total_harga'])} dari budget {rupiah(budget)}")
        st.progress(terpakai)
        if sisa >= 0:
            st.success(f"Sisa budget: {rupiah(sisa)}")
        else:
            st.error(f"Menu melebihi budget sebesar {rupiah(-sisa)}")

        # grafik
        st.subheader("Grafik")
        g1, g2 = st.columns(2)

        with g1:
            st.caption("Kalori menu vs target kalori (kkal)")
            df_kalori = pd.DataFrame(
                {"kkal": [hasil["total_kalori"], kalori]},
                index=["Kalori menu", "Target kalori"],
            )
            st.bar_chart(df_kalori)

        with g2:
            st.caption("Target makronutrien (gram)")
            df_makro = pd.DataFrame(
                {"gram": [makro["protein"], makro["karbo"], makro["lemak"]]},
                index=["Protein", "Karbo", "Lemak"],
            )
            st.bar_chart(df_makro)
# 7. DISCLAIMER
st.divider()
st.caption(
    "Aplikasi ini hanya perkiraan dan bukan pengganti saran ahli gizi atau dokter."
)