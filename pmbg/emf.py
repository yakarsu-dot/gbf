"""
EMK (Elektromotor Kuvvet) ve gerilim hesaplamaları.
Eksenel akılı PCB jeneratör için.
"""
import math
import numpy as np


def elektriksel_frekans(hiz_rpm, kutup_cifti):
    """
    Elektriksel frekans (Hz).
    f = p * n / 60
    """
    return kutup_cifti * hiz_rpm / 60


def faz_emk(frekans_Hz, faz_basina_sarim, sargi_faktoru, Phi_kutup_Wb):
    """
    Faz EMK (RMS) - temel bileşen (V).

    E_ph = 4.44 * f * N_ph * k_w * Phi_p

    Bu formül sinüsoidal akı dağılımı varsayar.
    PCB coreless jeneratörlerde gerçek dalga formu trapeze yakındır,
    bu nedenle 4.44 katsayısı iyi bir yaklaşımdır.
    """
    return 4.44 * frekans_Hz * faz_basina_sarim * sargi_faktoru * Phi_kutup_Wb


def hat_gerilimi(E_faz_V, baglanti="yildiz"):
    """
    Hat-hat gerilimi (RMS, boşta).
    Yıldız: V_LL = sqrt(3) * E_ph
    Üçgen: V_LL = E_ph
    """
    if baglanti == "yildiz":
        return math.sqrt(3) * E_faz_V
    else:
        return E_faz_V


def hat_gerilimi_yuklu(E_faz_V, I_faz_A, R_faz_ohm, baglanti="yildiz"):
    """
    Yük altında hat-hat gerilimi (RMS).
    V_ph = E_ph - I_ph * R_ph (resistif yük varsayımı, basitleştirilmiş)
    """
    V_faz = E_faz_V - I_faz_A * R_faz_ohm
    return hat_gerilimi(V_faz, baglanti)


def emk_dalga_formu(aci_elektriksel_derece, B_g, miknatıs_ark_derece,
                     faz_basina_sarim, sargi_faktoru, Phi_kutup_Wb,
                     frekans_Hz):
    """
    EMK dalga formunu hesaplar (zaman alanında).

    Basitleştirilmiş: temel bileşen + 3., 5., 7. harmonikler.

    Döndürür: EMK anlık değer dizisi (V)
    """
    theta = np.radians(aci_elektriksel_derece)
    alpha_p = miknatıs_ark_derece / 180.0

    # Fourier katsayıları (trapez dalga formu)
    E_peak = math.sqrt(2) * faz_emk(frekans_Hz, faz_basina_sarim,
                                      sargi_faktoru, Phi_kutup_Wb)

    emk = np.zeros_like(theta, dtype=float)

    for h in [1, 3, 5, 7, 9, 11]:
        # Trapez dalga Fourier katsayısı
        k_h = (4 / (h * math.pi)) * math.sin(h * alpha_p * math.pi / 2)
        # Sargı faktörü harmonik için (basitleştirilmiş)
        k_wh = sargi_faktoru * (1 if h == 1 else 0.9 / h)
        emk += E_peak * k_h * k_wh * np.sin(h * theta)

    return emk


def thd_hesapla(emk_dalga):
    """
    Toplam Harmonik Distorsiyon (THD) hesapla.
    FFT kullanarak temel bileşen ve harmonikleri bulur.
    """
    N = len(emk_dalga)
    fft = np.fft.rfft(emk_dalga)
    genlik = np.abs(fft) * 2 / N

    if len(genlik) < 2 or genlik[1] == 0:
        return 0

    # THD = sqrt(sum(V_h²)) / V_1 * 100
    temel = genlik[1]
    harmonikler_karesi = sum(genlik[2:]**2)
    thd = math.sqrt(harmonikler_karesi) / temel * 100

    return thd


def emk_ozeti(tasarim, geometri, manyetik, sargi):
    """
    EMK hesap özeti.

    Parametreler:
        tasarim: JeneratorTasarim nesnesi
        geometri: geometri_ozeti() çıktısı
        manyetik: manyetik_ozet() çıktısı
        sargi: sargi_ozeti() çıktısı

    Döndürür: dict
    """
    r = tasarim.rotor
    w = tasarim.sargi

    f = elektriksel_frekans(tasarim.spec.nominal_hiz_rpm, tasarim.kutup_cifti)

    E_ph = faz_emk(f, sargi["faz_basina_seri_sarim"],
                    sargi["sargi_faktoru"], manyetik["Phi_kutup_Wb"])

    V_LL = hat_gerilimi(E_ph, w.baglanti)

    # EMK dalga formu
    aci = np.linspace(0, 360, 361)
    dalga = emk_dalga_formu(
        aci, manyetik["B_g_ortalama_T"],
        r.miknatıs_ark_derece,
        sargi["faz_basina_seri_sarim"],
        sargi["sargi_faktoru"],
        manyetik["Phi_kutup_Wb"],
        f
    )
    thd = thd_hesapla(dalga)

    return {
        "frekans_Hz": f,
        "faz_emk_V": E_ph,
        "hat_gerilimi_V": V_LL,
        "thd_yuzde": thd,
        "emk_dalga_aci": aci,
        "emk_dalga_V": dalga,
    }
