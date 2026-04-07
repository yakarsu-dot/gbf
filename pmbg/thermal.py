"""
Basit termal kontrol hesaplamaları.
PCB stator için sıcaklık artışı tahmini.
"""
import math
from pmbg.utils import mm_to_m
from pmbg.materials import FR4


def pcb_sicaklik_artisi(P_cu_W, P_eddy_W, pcb_dis_cap_mm, pcb_ic_cap_mm,
                         h_konveksiyon=15):
    """
    PCB stator sıcaklık artışı tahmini (°C).

    Basit lumped-parameter model:
    T_artis = P_toplam / (h * A_yuzey)

    h: Konveksiyon katsayısı (W/m²·K)
       - Doğal konveksiyon: 5-15 W/m²·K
       - Zorlamalı (dönen rotor): 15-30 W/m²·K

    A_yuzey: İki taraflı PCB yüzey alanı
    """
    r_dis = mm_to_m(pcb_dis_cap_mm / 2)
    r_ic = mm_to_m(pcb_ic_cap_mm / 2)

    # İki taraflı yüzey alanı
    A = 2 * math.pi * (r_dis**2 - r_ic**2)

    P_toplam = P_cu_W + P_eddy_W

    if A * h_konveksiyon == 0:
        return float('inf')

    T_artis = P_toplam / (h_konveksiyon * A)
    return T_artis


def miknatıs_sicaklik_kontrol(T_ortam, T_artis_pcb, miknatıs_ozellikleri):
    """
    Mıknatıs sıcaklık kontrolü.
    Mıknatıs sıcaklığı, PCB'den radyasyonla ısınma + ortam sıcaklığı.

    NdFeB mıknatıslar yüksek sıcaklıkta Br kaybeder:
    - N42: max 80°C
    - N42SH: max 150°C
    """
    # Mıknatıs sıcaklığı ≈ ortam + PCB artışının %70'i (hava aralığı nedeniyle azalma)
    T_miknatıs = T_ortam + T_artis_pcb * 0.7

    max_T = miknatıs_ozellikleri["max_temp"]
    guvenli = T_miknatıs < max_T * 0.8  # %80 güvenlik marjı

    return {
        "miknatıs_sicaklik_C": T_miknatıs,
        "max_izin_sicaklik_C": max_T,
        "guvenli": guvenli,
        "uyari": None if guvenli else (
            f"UYARI: Mıknatıs sıcaklığı {T_miknatıs:.1f}°C, "
            f"max izin verilen: {max_T}°C! "
            f"Yüksek sıcaklık dereceli mıknatıs (SH/UH) kullanın."
        ),
    }


def termal_ozet(tasarim, kayiplar, T_ortam=25):
    """
    Termal analiz özeti.

    Parametreler:
        tasarim: JeneratorTasarim nesnesi
        kayiplar: kayip_ozeti() çıktısı
        T_ortam: Ortam sıcaklığı (°C)

    Döndürür: dict
    """
    s = tasarim.stator

    T_artis = pcb_sicaklik_artisi(
        kayiplar["bakir_kaybi_W"],
        kayiplar["eddy_current_kaybi_W"],
        s.dis_cap_mm, s.ic_cap_mm,
        h_konveksiyon=20  # Dönen rotorlar zorlamalı konveksiyon sağlar
    )

    T_pcb = T_ortam + T_artis
    pcb_guvenli = T_pcb < FR4["max_sicaklik"] * 0.8  # %80 güvenlik marjı

    miknatıs = miknatıs_sicaklik_kontrol(
        T_ortam, T_artis, tasarim.miknatıs_ozellikleri
    )

    return {
        "T_ortam_C": T_ortam,
        "T_artis_pcb_C": T_artis,
        "T_pcb_C": T_pcb,
        "pcb_guvenli": pcb_guvenli,
        "pcb_max_C": FR4["max_sicaklik"],
        "miknatıs": miknatıs,
        "pcb_uyari": None if pcb_guvenli else (
            f"UYARI: PCB sıcaklığı {T_pcb:.1f}°C, "
            f"FR4 Tg: {FR4['max_sicaklik']}°C!"
        ),
    }
