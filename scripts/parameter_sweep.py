#!/usr/bin/env python3
"""
Parametrik analiz betiği.
Farklı tasarım parametrelerini tarayarak optimum noktayı bulur.
"""
import os
import sys
import copy

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pmbg.parameters import JeneratorTasarim
from pmbg.performance import performans_ozeti


def kutup_sayisi_taramasi(tasarim_temel, kutup_araligi=None):
    """Kutup sayısı etkisi analizi."""
    if kutup_araligi is None:
        kutup_araligi = [8, 10, 12, 16, 20, 24]

    sonuclar = []
    for p in kutup_araligi:
        t = copy.deepcopy(tasarim_temel)
        t.rotor.kutup_sayisi = p
        try:
            s = performans_ozeti(t)
            sonuclar.append({
                "kutup": p,
                "verim": s["verim_yuzde"],
                "emk": s["emk"]["faz_emk_V"],
                "hat_gerilimi": s["emk"]["hat_gerilimi_V"],
                "tork": s["elektromanyetik_tork_Nm"],
                "frekans": s["emk"]["frekans_Hz"],
            })
        except Exception as e:
            print(f"  Kutup={p}: Hata - {e}")

    return sonuclar


def miknatıs_kalinlik_taramasi(tasarim_temel, kalinlik_araligi=None):
    """Mıknatıs kalınlığı etkisi analizi."""
    if kalinlik_araligi is None:
        kalinlik_araligi = np.arange(3, 15, 1)

    sonuclar = []
    for mk in kalinlik_araligi:
        t = copy.deepcopy(tasarim_temel)
        t.rotor.miknatıs_kalinlik_mm = mk
        try:
            s = performans_ozeti(t)
            sonuclar.append({
                "kalinlik_mm": mk,
                "B_g": s["manyetik"]["B_g_ortalama_T"],
                "verim": s["verim_yuzde"],
                "hat_gerilimi": s["emk"]["hat_gerilimi_V"],
            })
        except Exception as e:
            print(f"  Kalınlık={mk}mm: Hata - {e}")

    return sonuclar


def pcb_katman_taramasi(tasarim_temel, katman_araligi=None):
    """PCB katman sayısı etkisi analizi."""
    if katman_araligi is None:
        katman_araligi = [2, 4, 6, 8]

    sonuclar = []
    for kat in katman_araligi:
        t = copy.deepcopy(tasarim_temel)
        t.stator.katman_sayisi = kat
        try:
            s = performans_ozeti(t)
            sonuclar.append({
                "katman": kat,
                "verim": s["verim_yuzde"],
                "emk": s["emk"]["faz_emk_V"],
                "hat_gerilimi": s["emk"]["hat_gerilimi_V"],
                "direnc": s["sargi"]["faz_direnci_ohm"],
            })
        except Exception as e:
            print(f"  Katman={kat}: Hata - {e}")

    return sonuclar


def grafik_ciz_tarama(kutup_s, miknatıs_s, katman_s, cikti_dizin="output"):
    """Tarama sonuçlarını grafikle."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Parametrik Analiz Sonuçları", fontsize=14, fontweight='bold')

    # 1. Kutup sayısı - Verim ve Frekans
    if kutup_s:
        ax = axes[0, 0]
        x = [s["kutup"] for s in kutup_s]
        y1 = [s["verim"] for s in kutup_s]
        y2 = [s["frekans"] for s in kutup_s]

        ax_twin = ax.twinx()
        ax.bar(x, y1, width=1.5, color='#3498db', alpha=0.7, label="Verim (%)")
        ax_twin.plot(x, y2, 'ro-', linewidth=2, label="Frekans (Hz)")

        ax.set_xlabel("Kutup Sayısı")
        ax.set_ylabel("Verim (%)", color='#3498db')
        ax_twin.set_ylabel("Frekans (Hz)", color='r')
        ax.set_title("Kutup Sayısı Etkisi")
        ax.grid(True, alpha=0.3)

    # 2. Mıknatıs kalınlığı - B_g
    if miknatıs_s:
        ax = axes[0, 1]
        x = [s["kalinlik_mm"] for s in miknatıs_s]
        y1 = [s["B_g"] for s in miknatıs_s]
        y2 = [s["hat_gerilimi"] for s in miknatıs_s]

        ax.plot(x, y1, 'b-o', linewidth=2, label="B_g (T)")
        ax_twin = ax.twinx()
        ax_twin.plot(x, y2, 'r--s', linewidth=2, label="V_LL (V)")

        ax.set_xlabel("Mıknatıs Kalınlığı (mm)")
        ax.set_ylabel("B_g (T)", color='b')
        ax_twin.set_ylabel("Hat Gerilimi (V)", color='r')
        ax.set_title("Mıknatıs Kalınlığı Etkisi")
        ax.grid(True, alpha=0.3)

        lns = ax.get_lines() + ax_twin.get_lines()
        labs = [l.get_label() for l in lns]
        ax.legend(lns, labs)

    # 3. PCB katman - Verim ve Direnç
    if katman_s:
        ax = axes[1, 0]
        x = [s["katman"] for s in katman_s]
        y1 = [s["verim"] for s in katman_s]
        y2 = [s["direnc"] for s in katman_s]

        ax.bar(x, y1, width=0.8, color='#2ecc71', alpha=0.7, label="Verim (%)")
        ax_twin = ax.twinx()
        ax_twin.plot(x, y2, 'ro-', linewidth=2, label="R_faz (ohm)")

        ax.set_xlabel("PCB Katman Sayısı")
        ax.set_ylabel("Verim (%)", color='#2ecc71')
        ax_twin.set_ylabel("Faz Direnci (ohm)", color='r')
        ax.set_title("PCB Katman Sayısı Etkisi")
        ax.grid(True, alpha=0.3)

    # 4. Mıknatıs kalınlığı - Verim
    if miknatıs_s:
        ax = axes[1, 1]
        x = [s["kalinlik_mm"] for s in miknatıs_s]
        y = [s["verim"] for s in miknatıs_s]
        ax.plot(x, y, 'g-o', linewidth=2, markersize=8)
        ax.set_xlabel("Mıknatıs Kalınlığı (mm)")
        ax.set_ylabel("Verim (%)")
        ax.set_title("Mıknatıs Kalınlığı - Verim")
        ax.grid(True, alpha=0.3)

    plt.tight_layout()
    os.makedirs(cikti_dizin, exist_ok=True)
    dosya = os.path.join(cikti_dizin, "parametrik_analiz.png")
    plt.savefig(dosya, dpi=150, bbox_inches='tight')
    print(f"\nGrafik kaydedildi: {dosya}")


def main():
    print("=" * 50)
    print("  PARAMETRİK ANALİZ")
    print("=" * 50)

    tasarim = JeneratorTasarim()

    print("\n1. Kutup sayısı taraması...")
    kutup_s = kutup_sayisi_taramasi(tasarim)
    for s in kutup_s:
        print(f"   {s['kutup']:2d} kutup: Verim={s['verim']:.1f}%, "
              f"V_LL={s['hat_gerilimi']:.1f}V, f={s['frekans']:.1f}Hz")

    print("\n2. Mıknatıs kalınlığı taraması...")
    miknatıs_s = miknatıs_kalinlik_taramasi(tasarim)
    for s in miknatıs_s:
        print(f"   {s['kalinlik_mm']:.0f} mm: B_g={s['B_g']:.3f}T, "
              f"Verim={s['verim']:.1f}%, V_LL={s['hat_gerilimi']:.1f}V")

    print("\n3. PCB katman sayısı taraması...")
    katman_s = pcb_katman_taramasi(tasarim)
    for s in katman_s:
        print(f"   {s['katman']} katman: Verim={s['verim']:.1f}%, "
              f"V_LL={s['hat_gerilimi']:.1f}V, R={s['direnc']:.3f}ohm")

    grafik_ciz_tarama(kutup_s, miknatıs_s, katman_s)


if __name__ == "__main__":
    main()
