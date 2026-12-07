"""recommender.py - Logika rekomendasi menu (Anggota B).

Cara kerja singkat (algoritma GREEDY):
1. Tiap kali makan (pagi, siang, malam) wajib punya 1 karbohidrat, 1 protein, 1 sayur.
2. Untuk tiap kategori, makanan diurutkan dari yang paling "hemat":
   - karbohidrat dan sayur: kalori per rupiah (makin besar makin baik)
   - protein: gram protein per rupiah
3. Pilih makanan paling atas yang masih muat di budget, dengan menyisakan
   uang untuk slot lain yang belum terisi.
4. Kalau kalori masih di bawah target dan uang masih ada, tambahkan makanan
   dengan kalori per rupiah terbaik sampai target (maks. 105%) atau budget habis.
5. Kalau budget tidak cukup untuk menu minimal, beli makanan termurah
   sebanyak yang bisa dan beri pesan "Budget tidak cukup".
"""

import random

import pandas as pd

# ---------- Pengaturan (bisa diubah dengan mudah) ----------
# Berapa kandidat teratas yang boleh dipilih secara acak (supaya menu bervariasi)
JUMLAH_KANDIDAT = 3
WAKTU_MAKAN = ["pagi", "siang", "malam"]
# Pembagian target kalori harian ke tiap waktu makan
PEMBAGIAN_KALORI = {"pagi": 0.30, "siang": 0.40, "malam": 0.30}
# Kategori yang wajib ada di setiap waktu makan
KATEGORI_WAJIB = ["karbohidrat", "protein", "sayur"]
# Total kalori boleh melebihi target maksimal 5%
BATAS_LEBIH = 1.05
KOLOM_WAJIB = ["nama", "kategori", "harga", "kalori", "protein", "karbo", "lemak", "porsi"]


def muat_data(path):
    """Membaca file CSV makanan dan mengembalikannya sebagai DataFrame pandas."""
    data = pd.read_csv(path)
    # Pastikan semua kolom yang dibutuhkan ada
    for kolom in KOLOM_WAJIB:
        if kolom not in data.columns:
            raise ValueError("Kolom '" + kolom + "' tidak ditemukan di " + str(path))
    return data


def format_rupiah(angka):
    """Mengubah 15000 menjadi 'Rp 15.000'."""
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def siapkan_item(data):
    """Mengubah DataFrame menjadi list of dict agar mudah diproses dengan for-loop."""
    daftar = []
    for baris in data.to_dict("records"):
        harga = int(baris["harga"])
        if harga <= 0:
            continue  # lewati data yang harganya tidak valid
        daftar.append({
            "nama": str(baris["nama"]),
            "kategori": str(baris["kategori"]),
            "harga": harga,
            "kalori": int(round(baris["kalori"])),
            "protein": float(baris["protein"]),
            "karbo": float(baris["karbo"]),
            "lemak": float(baris["lemak"]),
        })
    return daftar


def hitung_skor(item):
    """Skor efisiensi per rupiah. Protein dinilai dari protein, lainnya dari kalori."""
    if item["kategori"] == "protein":
        return item["protein"] / item["harga"]
    return item["kalori"] / item["harga"]


def urutkan_efisien(daftar, kategori):
    """Ambil makanan satu kategori, urutkan dari skor tertinggi (paling hemat)."""
    hasil = []
    for item in daftar:
        if item["kategori"] == kategori:
            hasil.append(item)
    hasil.sort(key=hitung_skor, reverse=True)
    return hasil


def cari_termurah(daftar, kategori):
    """Cari makanan termurah di suatu kategori (kalau harga sama, ambil yang kalorinya lebih besar)."""
    termurah = None
    for item in daftar:
        if item["kategori"] != kategori:
            continue
        if termurah is None:
            termurah = item
        elif item["harga"] < termurah["harga"]:
            termurah = item
        elif item["harga"] == termurah["harga"] and item["kalori"] > termurah["kalori"]:
            termurah = item
    return termurah


def buat_item_menu(item, waktu):
    """Membuat dict satu baris menu sesuai format kesepakatan."""
    return {
        "waktu": waktu,
        "nama": item["nama"],
        "kategori": item["kategori"],
        "harga": item["harga"],
        "kalori": item["kalori"],
        "protein": item["protein"],
        "karbo": item["karbo"],
        "lemak": item["lemak"],
    }


def hitung_total_menu(menu):
    """Menjumlahkan harga, kalori, dan makro dari seluruh item menu."""
    harga = 0
    kalori = 0
    protein = 0.0
    karbo = 0.0
    lemak = 0.0
    for item in menu:
        harga += item["harga"]
        kalori += item["kalori"]
        protein += item["protein"]
        karbo += item["karbo"]
        lemak += item["lemak"]
    return {
        "harga": harga,
        "kalori": kalori,
        "protein": round(protein, 1),
        "karbo": round(karbo, 1),
        "lemak": round(lemak, 1),
    }


def pilih_menu_dasar(slot, peringkat, termurah, budget, target_kalori):
    """Langkah greedy 1: isi 9 slot (3 waktu x 3 kategori) dengan pilihan paling efisien.

    Sebelum memilih, kita hitung dulu uang minimal yang harus disisakan untuk
    slot yang belum terisi, supaya budget tidak habis di tengah jalan.
    Kalori juga dijaga: menu dasar tidak boleh sudah melewati batas target.
    """
    menu = []
    total_harga = 0
    total_kalori = 0
    batas_kalori = target_kalori * BATAS_LEBIH

    # Kalori terkecil tiap kategori (untuk menghitung kalori minimal slot yang tersisa)
    kalori_minimal = {}
    for kategori in KATEGORI_WAJIB:
        kalori_minimal[kategori] = peringkat[kategori][0]["kalori"]
        for item in peringkat[kategori]:
            if item["kalori"] < kalori_minimal[kategori]:
                kalori_minimal[kategori] = item["kalori"]
    dipakai = {}  # nama makanan yang sudah dipakai per kategori (supaya bervariasi)
    for kategori in KATEGORI_WAJIB:
        dipakai[kategori] = []

    for i in range(len(slot)):
        waktu = slot[i][0]
        kategori = slot[i][1]

        # Uang minimal untuk slot-slot sesudah ini
        sisa_minimal = 0
        for j in range(i + 1, len(slot)):
            sisa_minimal += termurah[slot[j][1]]["harga"]
        batas = budget - total_harga - sisa_minimal

        # Kalori minimal untuk slot-slot sesudah ini
        sisa_kalori_minimal = 0
        for j in range(i + 1, len(slot)):
            sisa_kalori_minimal += kalori_minimal[slot[j][1]]

        # Prioritas 1: kumpulkan makanan yang belum dipakai, masih muat budget, dan
        # tidak membuat kalori melewati batas (urut paling efisien),
        # lalu pilih ACAK dari JUMLAH_KANDIDAT teratas supaya menu tidak selalu sama
        kandidat = []
        for item in peringkat[kategori]:
            if item["nama"] in dipakai[kategori] or item["harga"] > batas:
                continue
            if total_kalori + item["kalori"] + sisa_kalori_minimal > batas_kalori:
                continue
            kandidat.append(item)
        pilihan = None
        if len(kandidat) > 0:
            pilihan = random.choice(kandidat[:JUMLAH_KANDIDAT])
        # Prioritas 1b: kalau semua terlalu berkalori, abaikan batas kalori (budget tetap dijaga)
        if pilihan is None:
            for item in peringkat[kategori]:
                if item["nama"] not in dipakai[kategori] and item["harga"] <= batas:
                    pilihan = item
                    break
        # Prioritas 2: kalau semua sudah dipakai, boleh mengulang
        if pilihan is None:
            for item in peringkat[kategori]:
                if item["harga"] <= batas:
                    pilihan = item
                    break

        menu.append(buat_item_menu(pilihan, waktu))
        dipakai[kategori].append(pilihan["nama"])
        total_harga += pilihan["harga"]
        total_kalori += pilihan["kalori"]
    return menu


def tambah_item_kalori(menu, semua, target_kalori, budget):
    """Langkah greedy 2: tambah makanan sampai kalori mendekati target atau budget habis."""
    total_harga = 0
    kalori_waktu = {}
    for waktu in WAKTU_MAKAN:
        kalori_waktu[waktu] = 0
    for item in menu:
        total_harga += item["harga"]
        kalori_waktu[item["waktu"]] += item["kalori"]

    batas_kalori = target_kalori * BATAS_LEBIH

    while True:
        total_kalori = 0
        for waktu in WAKTU_MAKAN:
            total_kalori += kalori_waktu[waktu]
        if total_kalori >= target_kalori:
            break  # target sudah tercapai

        # Urutkan waktu makan dari yang paling kekurangan kalori
        pasangan = []
        for waktu in WAKTU_MAKAN:
            kekurangan = target_kalori * PEMBAGIAN_KALORI[waktu] - kalori_waktu[waktu]
            pasangan.append((kekurangan, waktu))
        pasangan.sort(reverse=True)

        ditambah = False
        for kekurangan, waktu in pasangan:
            nama_sudah_ada = []
            for item in menu:
                if item["waktu"] == waktu:
                    nama_sudah_ada.append(item["nama"])

            nama_seluruh_menu = []
            for item in menu:
                nama_seluruh_menu.append(item["nama"])

            # Cari makanan dengan kalori per rupiah terbaik yang masih muat.
            # Putaran pertama: hanya makanan yang belum ada di menu sama sekali (supaya variatif).
            # Putaran kedua: boleh mengulang makanan di waktu makan lain.
            terbaik = None
            for boleh_ulang in [False, True]:
                kandidat = []
                for item in semua:
                    if item["kategori"] == "sayur":
                        continue  # sayur sudah ada di menu dasar
                    if item["nama"] in nama_sudah_ada:
                        continue  # jangan dobel di waktu makan yang sama
                    if not boleh_ulang and item["nama"] in nama_seluruh_menu:
                        continue
                    if total_harga + item["harga"] > budget:
                        continue
                    if total_kalori + item["kalori"] > batas_kalori:
                        continue
                    kandidat.append(item)
                if len(kandidat) > 0:
                    # Urutkan dari kalori per rupiah terbaik, lalu pilih acak dari yang teratas
                    kandidat.sort(key=lambda x: x["kalori"] / x["harga"], reverse=True)
                    terbaik = random.choice(kandidat[:JUMLAH_KANDIDAT])
                    break

            if terbaik is not None:
                menu.append(buat_item_menu(terbaik, waktu))
                total_harga += terbaik["harga"]
                kalori_waktu[waktu] += terbaik["kalori"]
                ditambah = True
                break

        if not ditambah:
            break  # tidak ada lagi yang bisa ditambah
    return menu


def pilih_menu_budget_kecil(slot, termurah, budget):
    """Budget tidak cukup: beli makanan termurah sebanyak yang masih terjangkau."""
    menu = []
    total_harga = 0
    for waktu, kategori in slot:
        item = termurah[kategori]
        if total_harga + item["harga"] <= budget:
            menu.append(buat_item_menu(item, waktu))
            total_harga += item["harga"]
    return menu


def rekomendasi_menu(target_kalori, budget, data):
    """Menyusun menu 3x makan sesuai target kalori dan budget.

    Return: {"menu": [...], "total_harga": int, "total_kalori": int, "pesan": str}
    """
    if target_kalori <= 0:
        raise ValueError("Target kalori harus lebih dari 0.")
    if budget < 0:
        raise ValueError("Budget tidak boleh negatif.")

    semua = siapkan_item(data)

    # Siapkan peringkat efisiensi dan makanan termurah tiap kategori wajib
    peringkat = {}
    termurah = {}
    for kategori in KATEGORI_WAJIB:
        peringkat[kategori] = urutkan_efisien(semua, kategori)
        if len(peringkat[kategori]) == 0:
            raise ValueError("Data makanan tidak punya kategori '" + kategori + "'.")
        termurah[kategori] = cari_termurah(semua, kategori)

    # Daftar slot: pagi (karbo, protein, sayur), siang (...), malam (...)
    slot = []
    for waktu in WAKTU_MAKAN:
        for kategori in KATEGORI_WAJIB:
            slot.append((waktu, kategori))

    # Biaya menu paling murah yang masih lengkap (3 waktu x 3 kategori)
    biaya_minimal = 0
    for waktu, kategori in slot:
        biaya_minimal += termurah[kategori]["harga"]

    if budget < biaya_minimal:
        # Kasus budget terlalu kecil: jangan error, beri menu terbaik yang terjangkau
        menu = pilih_menu_budget_kecil(slot, termurah, budget)
        pesan = ("Budget tidak cukup. Menu lengkap 3x makan (karbohidrat, protein, sayur) "
                 "minimal " + format_rupiah(biaya_minimal) + ". Ini menu terbaik yang bisa "
                 "dibeli dengan " + format_rupiah(budget) + ".")
        if len(menu) == 0:
            pesan += " Belum ada makanan yang bisa dibeli."
    else:
        menu = pilih_menu_dasar(slot, peringkat, termurah, budget, target_kalori)
        menu = tambah_item_kalori(menu, semua, target_kalori, budget)
        total = hitung_total_menu(menu)
        persen = total["kalori"] / target_kalori * 100
        sisa = budget - total["harga"]
        if persen < 90:
            pesan = ("Menu sesuai budget, tetapi baru memenuhi " + str(round(persen)) +
                     "% target kalori. Naikkan budget untuk menambah porsi.")
        else:
            pesan = ("Menu sesuai budget dan mendekati target kalori (" + str(round(persen)) +
                     "%). Sisa budget: " + format_rupiah(sisa) + ".")

    # Urutkan menu: pagi, siang, malam
    menu_urut = []
    for waktu in WAKTU_MAKAN:
        for item in menu:
            if item["waktu"] == waktu:
                menu_urut.append(item)

    total = hitung_total_menu(menu_urut)
    return {
        "menu": menu_urut,
        "total_harga": total["harga"],
        "total_kalori": total["kalori"],
        "pesan": pesan,
    }


if __name__ == "__main__":
    # Coba cepat: python recommender.py
    data_makanan = muat_data("data/makanan.csv")
    hasil = rekomendasi_menu(2000, 40000, data_makanan)
    for item in hasil["menu"]:
        print(item["waktu"], "-", item["nama"], format_rupiah(item["harga"]), item["kalori"], "kkal")
    print("Total:", format_rupiah(hasil["total_harga"]), hasil["total_kalori"], "kkal")
    print(hasil["pesan"])