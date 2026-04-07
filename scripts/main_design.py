#!/usr/bin/env python3
"""
Ana tasarım betiği.
Eksenel akılı, PCB statorlu, bobinsiz sabit mıknatıslı jeneratör hesaplayıcı.

Kullanım:
    python scripts/main_design.py                        # Varsayılan parametreler
    python scripts/main_design.py --config config.yaml   # Özel parametreler
    python scripts/main_design.py --plot                  # Grafiklerle birlikte
    python scripts/main_design.py --verbose               # Detaylı çıktı
"""
import argparse
import os
import sys

# Proje kök dizinini Python yoluna ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pmbg.parameters import JeneratorTasarim
from pmbg.performance import performans_ozeti, performans_hiz_taramasi


def sonuc_yazdir(sonuc, verbose=False):
    """Hesap sonuçlarını tablo formatında yazdırır."""
    print("\n" + "=" * 65)
    print("  SABİT MIKNATISLI BOBİNSİZ PCB JENERATÖR - TASARIM SONUÇLARI")
    print("  Topoloji: Eksenel Akı, Sandwich (Rotor-PCB-Rotor), Coreless")
    print("=" * 65)

    # Geometri
    geo = sonuc["geometri"]
    print("\n--- GEOMETRİ ---")
    print(f"  Ortalama yarıçap        : {geo['ortalama_yaricap_mm']:.1f} mm")
    print(f"  Aktif (radyal) uzunluk   : {geo['aktif_uzunluk_mm']:.1f} mm")
    print(f"  Kutup adımı (ortalama)   : {geo['kutup_adimi_mm']:.1f} mm")
    print(f"  Mıknatıs genişliği       : {geo['miknatıs_genisligi_mm']:.1f} mm")
    print(f"  Mıknatıs alanı (tek)     : {geo['miknatıs_alani_m2']*1e4:.2f} cm²")
    print(f"  Toplam hava aralığı      : {geo['toplam_hava_araligi_mm']:.1f} mm")
    print(f"  Toplam bobin sayısı      : {geo['toplam_bobin_sayisi']}")
    print(f"  Faz başına bobin         : {geo['faz_basina_bobin']}")

    # Manyetik
    mag = sonuc["manyetik"]
    print("\n--- MANYETİK DEVRE ---")
    print(f"  Hava aralığı B (ort.)    : {mag['B_g_ortalama_T']:.3f} T")
    print(f"  Hava aralığı B (tepe)    : {mag['B_g_tepe_T']:.3f} T")
    print(f"  Kutup başına akı         : {mag['Phi_kutup_Wb']*1e3:.3f} mWb")
    print(f"  Back-iron akı yoğunluğu  : {mag['B_back_iron_T']:.3f} T")
    if mag["doyma_uyarisi"]:
        print(f"  *** {mag['doyma_uyarisi']}")

    # Sargı
    sar = sonuc["sargi"]
    print("\n--- SARGI (PCB İZ) ---")
    print(f"  Sargı faktörü            : {sar['sargi_faktoru']:.3f}")
    print(f"    Dağılım faktörü        : {sar['dagilim_faktoru']:.3f}")
    print(f"    Adım faktörü           : {sar['adim_faktoru']:.3f}")
    print(f"  Faz başına seri sarım    : {sar['faz_basina_seri_sarim']}")
    print(f"  Faz direnci              : {sar['faz_direnci_ohm']:.3f} ohm")
    print(f"  İz kesit alanı           : {sar['iz_kesit_alani_mm2']:.4f} mm²")
    print(f"  Maks. akım kapasitesi    : {sar['max_akim_A']:.2f} A")

    # EMK
    emk = sonuc["emk"]
    print("\n--- EMK ve GERİLİM ---")
    print(f"  Elektriksel frekans      : {emk['frekans_Hz']:.1f} Hz")
    print(f"  Faz EMK (boşta, RMS)     : {emk['faz_emk_V']:.2f} V")
    print(f"  Hat gerilimi (boşta)     : {emk['hat_gerilimi_V']:.2f} V")
    print(f"  Hat gerilimi (yüklü)     : {sonuc['hat_gerilimi_yuklu_V']:.2f} V")
    print(f"  THD                      : {emk['thd_yuzde']:.1f} %")

    # Performans
    print("\n--- PERFORMANS ---")
    print(f"  Nominal güç              : {1000:.0f} W")  # Hedef
    print(f"  Nominal akım (faz)       : {sonuc['nominal_akim_A']:.2f} A")
    print(f"  Elektromanyetik tork     : {sonuc['elektromanyetik_tork_Nm']:.2f} Nm")
    print(f"  Verim                    : {sonuc['verim_yuzde']:.1f} %")
    print(f"  Gerilim regülasyonu      : {sonuc['gerilim_regulasyonu_yuzde']:.1f} %")
    print(f"  Cogging tork             : {sonuc['cogging']['cogging_tork_Nm']:.1f} Nm ({sonuc['cogging']['aciklama']})")

    if sonuc["akim_uyarisi"]:
        print(f"\n  *** {sonuc['akim_uyarisi']}")

    # Kayıplar
    kay = sonuc["kayiplar"]
    print("\n--- KAYIPLAR ---")
    print(f"  Bakır kaybı              : {kay['bakir_kaybi_W']:.2f} W")
    print(f"  Eddy current kaybı       : {kay['eddy_current_kaybi_W']:.2f} W")
    print(f"  Mekanik kayıp            : {kay['mekanik_kayip_W']:.2f} W")
    print(f"  Ek kayıplar              : {kay['ek_kayip_W']:.2f} W")
    print(f"  TOPLAM KAYIP             : {kay['toplam_kayip_W']:.2f} W")
    print(f"  Demir kaybı              : 0 W (coreless tasarım)")
    print(f"  Rotor kütlesi (tahmini)  : {kay['rotor_kutle_kg']:.2f} kg")

    # Termal
    ter = sonuc["termal"]
    print("\n--- TERMAL ---")
    print(f"  Ortam sıcaklığı          : {ter['T_ortam_C']:.0f} °C")
    print(f"  PCB sıcaklık artışı      : {ter['T_artis_pcb_C']:.1f} °C")
    print(f"  PCB sıcaklığı            : {ter['T_pcb_C']:.1f} °C (max: {ter['pcb_max_C']}°C)")
    print(f"  PCB güvenli              : {'EVET' if ter['pcb_guvenli'] else 'HAYIR'}")
    mik = ter["miknatıs"]
    print(f"  Mıknatıs sıcaklığı      : {mik['miknatıs_sicaklik_C']:.1f} °C (max: {mik['max_izin_sicaklik_C']}°C)")
    print(f"  Mıknatıs güvenli         : {'EVET' if mik['guvenli'] else 'HAYIR'}")

    if ter["pcb_uyari"]:
        print(f"  *** {ter['pcb_uyari']}")
    if mik["uyari"]:
        print(f"  *** {mik['uyari']}")

    print("\n" + "=" * 65)

    if verbose:
        print("\n--- DETAYLI BİLGİLER ---")
        print(f"  İz uzunluğu (bobin)      : {geo['iz_uzunlugu_bobin_mm']:.1f} mm")
        for k, v in sonuc.items():
            if isinstance(v, (int, float)):
                print(f"  {k}: {v}")


def grafik_ciz(sonuc, tasarim, kaydet=False, cikti_dizin="output"):
    """Tasarım grafiklerini çizer."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Sabit Mıknatıslı Bobinsiz PCB Jeneratör - Tasarım Analizi",
                 fontsize=14, fontweight='bold')

    # 1. EMK Dalga Formu
    ax1 = axes[0, 0]
    emk = sonuc["emk"]
    ax1.plot(emk["emk_dalga_aci"], emk["emk_dalga_V"], 'b-', linewidth=1.5)
    ax1.set_xlabel("Elektriksel Açı (derece)")
    ax1.set_ylabel("EMK (V)")
    ax1.set_title(f"EMK Dalga Formu (THD: {emk['thd_yuzde']:.1f}%)")
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=0, color='k', linewidth=0.5)

    # 2. Hız-Güç ve Hız-Verim
    ax2 = axes[0, 1]
    tarama = performans_hiz_taramasi(tasarim)
    ax2_twin = ax2.twinx()

    l1 = ax2.plot(tarama["hiz_rpm"], tarama["guc_W"], 'b-', linewidth=2, label="Güç (W)")
    l2 = ax2_twin.plot(tarama["hiz_rpm"], tarama["verim_yuzde"], 'r--', linewidth=2, label="Verim (%)")

    ax2.set_xlabel("Hız (RPM)")
    ax2.set_ylabel("Güç (W)", color='b')
    ax2_twin.set_ylabel("Verim (%)", color='r')
    ax2.set_title("Güç ve Verim - Hız Eğrisi")
    ax2.grid(True, alpha=0.3)

    lns = l1 + l2
    labs = [l.get_label() for l in lns]
    ax2.legend(lns, labs, loc='upper left')

    # 3. Hız-Gerilim
    ax3 = axes[1, 0]
    ax3.plot(tarama["hiz_rpm"], tarama["hat_gerilimi_V"], 'g-', linewidth=2)
    ax3.axhline(y=tasarim.spec.hedef_gerilim_V, color='r', linestyle='--',
                label=f"Hedef: {tasarim.spec.hedef_gerilim_V} V")
    ax3.set_xlabel("Hız (RPM)")
    ax3.set_ylabel("Hat Gerilimi (V)")
    ax3.set_title("Hat Gerilimi - Hız Eğrisi")
    ax3.grid(True, alpha=0.3)
    ax3.legend()

    # 4. Kayıp Dağılımı
    ax4 = axes[1, 1]
    kay = sonuc["kayiplar"]
    etiketler = ["Bakır", "Eddy\nCurrent", "Mekanik", "Ek"]
    degerler = [kay["bakir_kaybi_W"], kay["eddy_current_kaybi_W"],
                kay["mekanik_kayip_W"], kay["ek_kayip_W"]]
    renkler = ['#e74c3c', '#f39c12', '#3498db', '#95a5a6']

    bars = ax4.bar(etiketler, degerler, color=renkler, edgecolor='white', linewidth=1.5)
    for bar, val in zip(bars, degerler):
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.1f} W", ha='center', va='bottom', fontsize=10)
    ax4.set_ylabel("Kayıp (W)")
    ax4.set_title(f"Kayıp Dağılımı (Toplam: {kay['toplam_kayip_W']:.1f} W)")
    ax4.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()

    if kaydet:
        os.makedirs(cikti_dizin, exist_ok=True)
        dosya = os.path.join(cikti_dizin, "tasarim_analizi.png")
        plt.savefig(dosya, dpi=150, bbox_inches='tight')
        print(f"\nGrafik kaydedildi: {dosya}")
    else:
        plt.savefig("tasarim_analizi.png", dpi=150, bbox_inches='tight')
        print("\nGrafik kaydedildi: tasarim_analizi.png")


def main():
    parser = argparse.ArgumentParser(
        description="Sabit Mıknatıslı Bobinsiz PCB Jeneratör Tasarım Aracı"
    )
    parser.add_argument("--config", type=str, default=None,
                        help="YAML konfigürasyon dosyası yolu")
    parser.add_argument("--plot", action="store_true",
                        help="Grafikleri oluştur")
    parser.add_argument("--verbose", action="store_true",
                        help="Detaylı çıktı göster")
    parser.add_argument("--output", type=str, default="output",
                        help="Çıktı dizini (grafikler için)")

    args = parser.parse_args()

    # Parametreleri yükle
    if args.config:
        print(f"Konfigürasyon yükleniyor: {args.config}")
        tasarim = JeneratorTasarim.yaml_yukle(args.config)
    else:
        print("Varsayılan parametreler kullanılıyor.")
        tasarim = JeneratorTasarim()

    # Hesapla
    print("Hesaplama yapılıyor...")
    sonuc = performans_ozeti(tasarim)

    # Sonuçları yazdır
    sonuc_yazdir(sonuc, verbose=args.verbose)

    # Grafikleri çiz
    if args.plot:
        print("\nGrafikler oluşturuluyor...")
        grafik_ciz(sonuc, tasarim, kaydet=True, cikti_dizin=args.output)

    return sonuc


if __name__ == "__main__":
    main()
