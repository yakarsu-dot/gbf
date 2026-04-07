"""
Kayıp hesaplamaları.
Coreless PCB jeneratör: Demir kaybı YOK, sadece bakır ve eddy current kayıpları.
"""
import math
from pmbg.utils import mm_to_m, resistivity_at_temp, RHO_COPPER, MU_0


def bakir_kaybi(I_faz_A, R_faz_ohm, faz_sayisi):
    """
    Bakır (ohmic) kaybı (W).
    P_cu = m * I_ph² * R_ph
    """
    return faz_sayisi * I_faz_A**2 * R_faz_ohm


def eddy_current_kaybi_pcb(B_g_T, frekans_Hz, bakir_kalinlik_mm,
                            iz_genisligi_mm, iz_uzunlugu_toplam_mm,
                            katman_sayisi):
    """
    PCB bakır izlerindeki eddy current (Fuko akımı) kaybı (W).

    Coreless tasarımda mıknatıs alanı direkt bakır izlerden geçer,
    bu da eddy current kaybına neden olur.

    P_eddy = (pi² * f² * B² * d² * V_cu) / (6 * rho)

    d: bakır kalınlığı (manyetik alana dik boyut)
    V_cu: toplam bakır hacmi
    """
    rho = resistivity_at_temp(RHO_COPPER, 75)
    d = mm_to_m(bakir_kalinlik_mm)
    f = frekans_Hz
    B = B_g_T

    # Toplam bakır hacmi (tüm katmanlar)
    V_cu = (mm_to_m(iz_genisligi_mm) * d *
            mm_to_m(iz_uzunlugu_toplam_mm) * katman_sayisi)

    P_eddy = (math.pi**2 * f**2 * B**2 * d**2 * V_cu) / (6 * rho)
    return P_eddy


def mekanik_kayip(hiz_rpm, rotor_kutle_kg=None):
    """
    Mekanik kayıplar (yatak sürtünmesi + rüzgar direnci) (W).

    Ampirik formül:
    P_mech = k * (n/1000)²
    k ≈ 5-15 W küçük makineler için
    """
    k = 10  # W, küçük jeneratör için tipik
    if rotor_kutle_kg and rotor_kutle_kg > 5:
        k = 15
    return k * (hiz_rpm / 1000)**2


def rotor_kutle_tahmini(dis_cap_mm, ic_cap_mm, disk_kalinlik_mm,
                         miknatıs_kalinlik_mm, kutup_sayisi, miknatıs_ark_derece):
    """
    Rotor kütlesi tahmini (kg) - iki rotor diski + mıknatıslar.

    Çelik yoğunluk: 7850 kg/m³
    NdFeB yoğunluk: 7500 kg/m³
    """
    celik_yogunluk = 7850  # kg/m³
    miknatıs_yogunluk = 7500  # kg/m³

    r_dis = mm_to_m(dis_cap_mm / 2)
    r_ic = mm_to_m(ic_cap_mm / 2)

    # İki çelik disk
    disk_hacim = math.pi * (r_dis**2 - (mm_to_m(20))**2) * mm_to_m(disk_kalinlik_mm)
    disk_kutle = 2 * disk_hacim * celik_yogunluk

    # Mıknatıslar (iki rotordaki toplam)
    from pmbg.geometry import miknatıs_alani
    A_m = miknatıs_alani(ic_cap_mm, dis_cap_mm, kutup_sayisi, miknatıs_ark_derece)
    miknatıs_hacim = A_m * mm_to_m(miknatıs_kalinlik_mm) * kutup_sayisi * 2
    miknatıs_kutle = miknatıs_hacim * miknatıs_yogunluk

    return disk_kutle + miknatıs_kutle


def kayip_ozeti(tasarim, geometri, manyetik, sargi, I_faz_A):
    """
    Toplam kayıp hesabı.

    Döndürür: dict
    """
    r = tasarim.rotor
    s = tasarim.stator
    w = tasarim.sargi
    bakir = tasarim.bakir_ozellikleri

    # Bakır kaybı
    P_cu = bakir_kaybi(I_faz_A, sargi["faz_direnci_ohm"], tasarim.spec.faz_sayisi)

    # Eddy current kaybı
    toplam_iz = geometri["iz_uzunlugu_bobin_mm"] * geometri["toplam_bobin_sayisi"]
    P_eddy = eddy_current_kaybi_pcb(
        manyetik["B_g_ortalama_T"],
        tasarim.kutup_cifti * tasarim.spec.nominal_hiz_rpm / 60,
        bakir["kalinlik_mm"],
        s.iz_genisligi_mm,
        toplam_iz,
        s.katman_sayisi
    )

    # Mekanik kayıp
    rotor_kutle = rotor_kutle_tahmini(
        r.dis_cap_mm, r.ic_cap_mm, r.disk_kalinlik_mm,
        r.miknatıs_kalinlik_mm, r.kutup_sayisi, r.miknatıs_ark_derece
    )
    P_mech = mekanik_kayip(tasarim.spec.nominal_hiz_rpm, rotor_kutle)

    # Ek kayıplar (%1 kural)
    P_ek = 0.01 * tasarim.spec.nominal_guc_W

    P_toplam = P_cu + P_eddy + P_mech + P_ek

    return {
        "bakir_kaybi_W": P_cu,
        "eddy_current_kaybi_W": P_eddy,
        "mekanik_kayip_W": P_mech,
        "ek_kayip_W": P_ek,
        "toplam_kayip_W": P_toplam,
        "rotor_kutle_kg": rotor_kutle,
        # Not: Demir kaybı YOK (coreless tasarım)
    }
