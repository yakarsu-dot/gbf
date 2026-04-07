#!/usr/bin/env python3
"""
Rapor ve grafik üretim betiği.
Tasarım sonuçlarını metin raporu ve PNG grafikleri olarak kaydeder.
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pmbg.parameters import JeneratorTasarim
from pmbg.performance import performans_ozeti
from scripts.main_design import grafik_ciz


def rapor_olustur(tasarim, sonuc, cikti_dizin="output"):
    """Metin tabanlı tasarım raporu oluşturur."""
    os.makedirs(cikti_dizin, exist_ok=True)
    dosya = os.path.join(cikti_dizin, "tasarim_raporu.txt")

    with open(dosya, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("  SABİT MIKNATISLI BOBİNSİZ PCB JENERATÖR - TASARIM RAPORU\n")
        f.write(f"  Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write("=" * 70 + "\n")

        f.write("\n1. TASARIM PARAMETRELERİ\n")
        f.write("-" * 40 + "\n")
        f.write(f"  Hedef Güç          : {tasarim.spec.nominal_guc_W} W\n")
        f.write(f"  Hedef Hız          : {tasarim.spec.nominal_hiz_rpm} RPM\n")
        f.write(f"  Hedef Gerilim      : {tasarim.spec.hedef_gerilim_V} V (hat-hat)\n")
        f.write(f"  Faz Sayısı         : {tasarim.spec.faz_sayisi}\n")
        f.write(f"  Kutup Sayısı       : {tasarim.rotor.kutup_sayisi}\n")
        f.write(f"  Mıknatıs           : {tasarim.rotor.miknatıs_malzeme}\n")
        f.write(f"  PCB Katman         : {tasarim.stator.katman_sayisi}\n")
        f.write(f"  Bakır Kalınlık     : {tasarim.stator.bakir_oz} oz\n")
        f.write(f"  Bağlantı           : {tasarim.sargi.baglanti}\n")

        f.write("\n2. HESAP SONUÇLARI\n")
        f.write("-" * 40 + "\n")

        emk = sonuc["emk"]
        f.write(f"  Frekans            : {emk['frekans_Hz']:.1f} Hz\n")
        f.write(f"  Faz EMK            : {emk['faz_emk_V']:.2f} V\n")
        f.write(f"  Hat Gerilimi       : {emk['hat_gerilimi_V']:.2f} V (boşta)\n")
        f.write(f"  Hat Gerilimi       : {sonuc['hat_gerilimi_yuklu_V']:.2f} V (yüklü)\n")
        f.write(f"  Nominal Akım       : {sonuc['nominal_akim_A']:.2f} A\n")
        f.write(f"  Verim              : {sonuc['verim_yuzde']:.1f} %\n")
        f.write(f"  Tork               : {sonuc['elektromanyetik_tork_Nm']:.2f} Nm\n")

        f.write("\n3. KAYIPLAR\n")
        f.write("-" * 40 + "\n")
        kay = sonuc["kayiplar"]
        f.write(f"  Bakır Kaybı        : {kay['bakir_kaybi_W']:.2f} W\n")
        f.write(f"  Eddy Current       : {kay['eddy_current_kaybi_W']:.2f} W\n")
        f.write(f"  Mekanik            : {kay['mekanik_kayip_W']:.2f} W\n")
        f.write(f"  Ek                 : {kay['ek_kayip_W']:.2f} W\n")
        f.write(f"  TOPLAM             : {kay['toplam_kayip_W']:.2f} W\n")
        f.write(f"  Demir Kaybı        : 0 W (coreless)\n")

        f.write("\n4. TERMAL ANALİZ\n")
        f.write("-" * 40 + "\n")
        ter = sonuc["termal"]
        f.write(f"  PCB Sıcaklık Artışı: {ter['T_artis_pcb_C']:.1f} °C\n")
        f.write(f"  PCB Sıcaklığı      : {ter['T_pcb_C']:.1f} °C\n")
        f.write(f"  PCB Güvenli        : {'EVET' if ter['pcb_guvenli'] else 'HAYIR'}\n")
        mik = ter["miknatıs"]
        f.write(f"  Mıknatıs Sıcaklığı: {mik['miknatıs_sicaklik_C']:.1f} °C\n")
        f.write(f"  Mıknatıs Güvenli   : {'EVET' if mik['guvenli'] else 'HAYIR'}\n")

        # Uyarılar
        uyarilar = []
        if sonuc["akim_uyarisi"]:
            uyarilar.append(sonuc["akim_uyarisi"])
        if sonuc["manyetik"]["doyma_uyarisi"]:
            uyarilar.append(sonuc["manyetik"]["doyma_uyarisi"])
        if ter["pcb_uyari"]:
            uyarilar.append(ter["pcb_uyari"])
        if mik["uyari"]:
            uyarilar.append(mik["uyari"])

        if uyarilar:
            f.write("\n5. UYARILAR\n")
            f.write("-" * 40 + "\n")
            for u in uyarilar:
                f.write(f"  *** {u}\n")

        f.write("\n" + "=" * 70 + "\n")

    print(f"Rapor kaydedildi: {dosya}")
    return dosya


def main():
    cikti = "output"

    tasarim = JeneratorTasarim()
    sonuc = performans_ozeti(tasarim)

    rapor_olustur(tasarim, sonuc, cikti)
    grafik_ciz(sonuc, tasarim, kaydet=True, cikti_dizin=cikti)

    print("\nTüm dosyalar 'output/' dizinine kaydedildi.")


if __name__ == "__main__":
    main()
