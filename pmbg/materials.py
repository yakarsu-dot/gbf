"""
Mıknatıs ve PCB malzeme veritabanı.
"""

# NdFeB mıknatıs dereceleri
# Br: Remanans (T), Hc: Koersivite (kA/m), BHmax: Enerji çarpımı (kJ/m³)
# mu_rec: Rölatif rekoil geçirgenlik, max_temp: Maks çalışma sıcaklığı (°C)
MIKNATISLAR = {
    "N35": {
        "Br": 1.17,
        "Hc": 868,
        "BHmax": 263,
        "mu_rec": 1.05,
        "max_temp": 80,
    },
    "N42": {
        "Br": 1.30,
        "Hc": 915,
        "BHmax": 318,
        "mu_rec": 1.05,
        "max_temp": 80,
    },
    "N52": {
        "Br": 1.44,
        "Hc": 900,
        "BHmax": 390,
        "mu_rec": 1.05,
        "max_temp": 60,
    },
    "N42SH": {
        "Br": 1.28,
        "Hc": 910,
        "BHmax": 310,
        "mu_rec": 1.05,
        "max_temp": 150,
    },
}

# PCB bakır özellikleri (oz cinsinden kalınlık)
PCB_BAKIR = {
    "1oz": {
        "kalinlik_mm": 0.035,
        "max_akim_ic_A_mm": 0.5,  # İç katman A/mm iz genişliği (yaklaşık)
        "max_akim_dis_A_mm": 0.8,  # Dış katman A/mm iz genişliği
    },
    "2oz": {
        "kalinlik_mm": 0.070,
        "max_akim_ic_A_mm": 1.0,
        "max_akim_dis_A_mm": 1.6,
    },
    "3oz": {
        "kalinlik_mm": 0.105,
        "max_akim_ic_A_mm": 1.5,
        "max_akim_dis_A_mm": 2.4,
    },
    "4oz": {
        "kalinlik_mm": 0.140,
        "max_akim_ic_A_mm": 2.0,
        "max_akim_dis_A_mm": 3.2,
    },
}

# FR4 PCB özellikleri
FR4 = {
    "isil_iletkenlik": 0.25,       # W/(m·K)
    "max_sicaklik": 130,            # °C (Tg sıcaklığı)
    "dielektrik_sabiti": 4.5,
    "yogunluk": 1850,               # kg/m³
}


def miknatisi_al(isim):
    """Mıknatıs özelliklerini döndürür."""
    if isim not in MIKNATISLAR:
        raise ValueError(f"Bilinmeyen mıknatıs: {isim}. Mevcut: {list(MIKNATISLAR.keys())}")
    return MIKNATISLAR[isim]


def pcb_bakir_al(oz):
    """PCB bakır özelliklerini döndürür."""
    anahtar = f"{oz}oz"
    if anahtar not in PCB_BAKIR:
        raise ValueError(f"Bilinmeyen bakır kalınlığı: {oz}oz. Mevcut: {list(PCB_BAKIR.keys())}")
    return PCB_BAKIR[anahtar]
