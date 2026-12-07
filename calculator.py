"""Modul perhitungan BMI, BMR, dan kebutuhan kalori."""

AKTIVITAS = {
    "Sangat jarang olahraga": 1.2,     # jarang olahraga
    "Olahraga ringan (1-3x/minggu)": 1.375,    # olahraga 1-3x/minggu
    "Olahraga sedang (3-5x/minggu)": 1.55,     # olahraga 3-5x/minggu
    "Olahraga berat (6-7x/minggu)": 1.725,     # olahraga 6-7x/minggu
}

GENDER = ("laki-laki", "perempuan")


def hitung_bmi(berat_kg, tinggi_cm):
    """BMI = berat (kg) / tinggi (m) kuadrat."""
    if berat_kg <= 0 or tinggi_cm <= 0:
        raise ValueError("Berat dan tinggi harus lebih dari 0")
    tinggi_m = tinggi_cm / 100
    return round(berat_kg / (tinggi_m ** 2), 1)


def kategori_bmi(bmi):
    """Kategori BMI menurut standar WHO."""
    if bmi < 18.5:
        return "Kurus"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Gemuk"
    else:
        return "Obesitas"


def hitung_bmr(berat_kg, tinggi_cm, usia, gender):
    """BMR = kalori yang dibakar tubuh saat istirahat."""
    if berat_kg <= 0 or tinggi_cm <= 0 or usia <= 0:
        raise ValueError("Berat, tinggi, dan usia harus lebih dari 0")
    if gender not in GENDER:
        raise ValueError("Gender harus 'laki-laki' atau 'perempuan'")

    bmr = 10 * berat_kg + 6.25 * tinggi_cm - 5 * usia
    if gender == "laki-laki":
        bmr += 5
    else:
        bmr -= 161
    return round(bmr, 1)


def hitung_kalori_harian(bmr, aktivitas):
    """Total kebutuhan kalori harian (TDEE) = BMR x faktor aktivitas."""
    if aktivitas not in AKTIVITAS:
        raise ValueError(f"Aktivitas harus salah satu dari {list(AKTIVITAS)}")
    return round(bmr * AKTIVITAS[aktivitas], 1)


def hitung_target_makro(kalori):
    """Target gram protein (15%), karbo (60%), lemak (25%)."""
    return {
        "protein": round(kalori * 0.15 / 4, 1),
        "karbo": round(kalori * 0.60 / 4, 1),
        "lemak": round(kalori * 0.25 / 9, 1),
    }