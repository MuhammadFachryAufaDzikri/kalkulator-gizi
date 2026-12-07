"""Tes untuk recommender.py (Anggota B). Jalankan dari folder utama: pytest"""

import os
import random
import sys

import pytest

# Supaya recommender.py (di folder utama) bisa di-import dari folder tests/
FOLDER_UTAMA = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, FOLDER_UTAMA)

import recommender  # noqa: E402

PATH_CSV = os.path.join(FOLDER_UTAMA, "data", "makanan.csv")


@pytest.fixture
def data():
    """Data makanan asli dari CSV, dipakai ulang di banyak tes."""
    random.seed(42)  # kunci angka acak supaya hasil tes selalu sama
    return recommender.muat_data(PATH_CSV)


def test_muat_data_kolom_dan_jumlah(data):
    # CSV harus punya 30-50 baris dan semua kolom yang disepakati
    assert 30 <= len(data) <= 50
    for kolom in ["nama", "kategori", "harga", "kalori", "protein", "karbo", "lemak", "porsi"]:
        assert kolom in data.columns


def test_kategori_dan_nilai_data_valid(data):
    kategori_sah = {"karbohidrat", "protein", "sayur", "buah", "lainnya"}
    assert set(data["kategori"]) <= kategori_sah
    # Setiap kategori utama punya minimal 5 makanan
    for kategori in ["karbohidrat", "protein", "sayur"]:
        assert (data["kategori"] == kategori).sum() >= 5
    # Harga dan kalori tidak boleh nol atau negatif
    assert (data["harga"] > 0).all()
    assert (data["kalori"] > 0).all()


@pytest.mark.parametrize("budget", [21000, 30000, 45000, 80000, 150000])
def test_total_harga_tidak_melebihi_budget(data, budget):
    hasil = recommender.rekomendasi_menu(2000, budget, data)
    assert hasil["total_harga"] <= budget


@pytest.mark.parametrize("budget", [30000, 50000, 100000])
def test_setiap_waktu_makan_punya_kategori_utama(data, budget):
    hasil = recommender.rekomendasi_menu(2000, budget, data)
    for waktu in ["pagi", "siang", "malam"]:
        kategori_waktu_ini = []
        for item in hasil["menu"]:
            if item["waktu"] == waktu:
                kategori_waktu_ini.append(item["kategori"])
        assert "karbohidrat" in kategori_waktu_ini
        assert "protein" in kategori_waktu_ini
        assert "sayur" in kategori_waktu_ini


def test_kalori_mendekati_target_jika_budget_cukup(data):
    hasil = recommender.rekomendasi_menu(2000, 60000, data)
    assert 0.9 * 2000 <= hasil["total_kalori"] <= 1.05 * 2000


def test_total_kalori_konsisten_dengan_isi_menu(data):
    hasil = recommender.rekomendasi_menu(2000, 45000, data)
    total = recommender.hitung_total_menu(hasil["menu"])
    assert hasil["total_harga"] == total["harga"]
    assert hasil["total_kalori"] == total["kalori"]


@pytest.mark.parametrize("budget", [0, 1000, 5000, 15000, 20999])
def test_budget_kecil_tidak_error(data, budget):
    hasil = recommender.rekomendasi_menu(2000, budget, data)
    assert hasil["total_harga"] <= budget
    assert "tidak cukup" in hasil["pesan"].lower()


def test_pesan_tidak_menyebut_budget_kurang_jika_cukup(data):
    hasil = recommender.rekomendasi_menu(2000, 50000, data)
    assert "tidak cukup" not in hasil["pesan"].lower()


def test_format_item_menu_sesuai_kesepakatan(data):
    hasil = recommender.rekomendasi_menu(2000, 40000, data)
    assert set(hasil.keys()) == {"menu", "total_harga", "total_kalori", "pesan"}
    kunci_item = {"waktu", "nama", "kategori", "harga", "kalori", "protein", "karbo", "lemak"}
    for item in hasil["menu"]:
        assert set(item.keys()) == kunci_item


def test_menu_bervariasi_antar_waktu_makan(data):
    hasil = recommender.rekomendasi_menu(2000, 60000, data)
    nama_protein = set()
    for item in hasil["menu"]:
        if item["kategori"] == "protein":
            nama_protein.add(item["nama"])
    assert len(nama_protein) >= 2


def test_hitung_total_menu_manual():
    menu = [
        {"waktu": "pagi", "nama": "A", "kategori": "karbohidrat", "harga": 3000,
         "kalori": 200, "protein": 4.0, "karbo": 40.0, "lemak": 1.0},
        {"waktu": "pagi", "nama": "B", "kategori": "protein", "harga": 2000,
         "kalori": 150, "protein": 9.0, "karbo": 7.0, "lemak": 9.0},
    ]
    total = recommender.hitung_total_menu(menu)
    assert total == {"harga": 5000, "kalori": 350, "protein": 13.0, "karbo": 47.0, "lemak": 10.0}


def test_hitung_total_menu_kosong():
    total = recommender.hitung_total_menu([])
    assert total["harga"] == 0
    assert total["kalori"] == 0


def test_input_tidak_valid(data):
    with pytest.raises(ValueError):
        recommender.rekomendasi_menu(0, 30000, data)
    with pytest.raises(ValueError):
        recommender.rekomendasi_menu(2000, -1, data)


def test_menu_berbeda_untuk_seed_berbeda(data):
    # Karena ada unsur acak, menu tidak boleh selalu sama persis
    kumpulan_menu = set()
    for seed in range(20):
        random.seed(seed)
        hasil = recommender.rekomendasi_menu(2000, 45000, data)
        nama_menu = []
        for item in hasil["menu"]:
            nama_menu.append(item["nama"])
        kumpulan_menu.add(tuple(nama_menu))
    assert len(kumpulan_menu) > 1


def test_kalori_tidak_melewati_batas_untuk_target_kecil(data):
    # Target kecil (1500) tidak boleh dilewati lebih dari 5%
    for seed in range(20):
        random.seed(seed)
        hasil = recommender.rekomendasi_menu(1500, 50000, data)
        assert hasil["total_kalori"] <= 1500 * 1.05