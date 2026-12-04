import pytest
from calculator import (
    hitung_bmi, kategori_bmi, hitung_bmr,
    hitung_kalori_harian, hitung_target_makro,
)


def test_bmi_normal():
    assert hitung_bmi(70, 170) == 24.2


def test_bmi_input_tidak_valid():
    with pytest.raises(ValueError):
        hitung_bmi(-5, 170)
    with pytest.raises(ValueError):
        hitung_bmi(70, 0)


def test_kategori_bmi():
    assert kategori_bmi(17) == "Kurus"
    assert kategori_bmi(22) == "Normal"
    assert kategori_bmi(27) == "Gemuk"
    assert kategori_bmi(32) == "Obesitas"


def test_bmr_laki_laki():
    # 10*70 + 6.25*170 - 5*20 + 5 = 1667.5
    assert hitung_bmr(70, 170, 20, "laki-laki") == 1667.5


def test_bmr_perempuan():
    # 10*70 + 6.25*170 - 5*20 - 161 = 1501.5
    assert hitung_bmr(70, 170, 20, "perempuan") == 1501.5


def test_bmr_gender_salah():
    with pytest.raises(ValueError):
        hitung_bmr(70, 170, 20, "lainnya")


def test_kalori_harian():
    assert hitung_kalori_harian(1667.5, "sedikit") == 2001.0


def test_kalori_aktivitas_salah():
    with pytest.raises(ValueError):
        hitung_kalori_harian(1667.5, "super")


def test_target_makro():
    hasil = hitung_target_makro(2000)
    assert hasil["protein"] == 75.0
    assert hasil["karbo"] == 300.0
    assert hasil["lemak"] == 55.6