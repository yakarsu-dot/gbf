"""
Eksenel akılı PCB jeneratör geometri hesaplamaları.
Disk şeklinde rotor, PCB stator, sandwich yapı.
"""
import math
from pmbg.utils import mm_to_m, deg_to_rad


def ortalama_yaricap(ic_cap_mm, dis_cap_mm):
    """Mıknatıs bölgesinin ortalama yarıçapı (mm)."""
    return (ic_cap_mm + dis_cap_mm) / 4  # çap/2 sonra ortala


def aktif_uzunluk(ic_cap_mm, dis_cap_mm):
    """Aktif (radyal) uzunluk = (D_dis - D_ic) / 2 (mm)."""
    return (dis_cap_mm - ic_cap_mm) / 2


def kutup_adimi(ic_cap_mm, dis_cap_mm, kutup_sayisi):
    """
    Ortalama yarıçaptaki kutup adımı (mm).
    tau_p = pi * D_ort / (2p) ama disk'te: tau_p = 2 * pi * R_ort / kutup_sayisi
    """
    r_ort = ortalama_yaricap(ic_cap_mm, dis_cap_mm)
    return 2 * math.pi * r_ort / kutup_sayisi


def miknatıs_genisligi(kutup_adimi_mm, miknatıs_ark_derece):
    """
    Mıknatıs genişliği (ark yönünde, ortalama yarıçapta, mm).
    alpha_p = miknatıs_ark / 180 (elektriksel derece oranı)
    """
    alpha_p = miknatıs_ark_derece / 180.0
    return alpha_p * kutup_adimi_mm


def miknatıs_alani(ic_cap_mm, dis_cap_mm, kutup_sayisi, miknatıs_ark_derece):
    """
    Tek bir mıknatısın yüzey alanı (m²).
    Halka dilimi geometrisi ile hesaplanır.
    """
    r_ic = mm_to_m(ic_cap_mm / 2)
    r_dis = mm_to_m(dis_cap_mm / 2)
    # Her mıknatısın kapladığı açı (mekanik radyan)
    alpha_p = miknatıs_ark_derece / 180.0
    aci_mek = alpha_p * 2 * math.pi / kutup_sayisi
    # Alan = (r_dis² - r_ic²) / 2 * aci
    alan = (r_dis**2 - r_ic**2) / 2 * aci_mek
    return alan


def toplam_hava_araligi(mekanik_aralik_mm, pcb_kalinlik_mm):
    """
    Toplam manyetik hava aralığı (mm).
    İki rotor arasındaki mesafe: 2 * mekanik_boşluk + PCB kalınlığı.
    """
    return 2 * mekanik_aralik_mm + pcb_kalinlik_mm


def pcb_iz_uzunlugu_spiral(ic_cap_mm, dis_cap_mm, sarim_sayisi, iz_genisligi_mm, iz_araligi_mm):
    """
    Spiral bobindeki tek bir katmanın toplam iz uzunluğunu hesaplar (mm).
    Her sarım, artan yarıçapta bir halka yayı olarak modellenir.
    """
    r_ic = ic_cap_mm / 2
    adim = iz_genisligi_mm + iz_araligi_mm
    toplam = 0
    for i in range(sarim_sayisi):
        r = r_ic + i * adim + adim / 2
        # Her sarım yaklaşık tam bir daire değil, kutup altında bir ark
        # Basitleştirilmiş: ortalama çevre uzunluğu
        toplam += 2 * math.pi * r
    return toplam


def pcb_iz_uzunlugu_bobin(ic_cap_mm, dis_cap_mm, kutup_sayisi, faz_sayisi,
                           sarim_sayisi, iz_genisligi_mm, iz_araligi_mm):
    """
    Tek bir bobinin iz uzunluğu (mm).
    Bobin açısal genişliği: 2*pi / (kutup_sayisi) olarak hesaplanır.
    Her sarım iç yarıçaptan dış yarıçapa radyal izlerle bağlanan
    iki yay parçasından oluşur.
    """
    r_ic = ic_cap_mm / 2
    r_dis = dis_cap_mm / 2
    radyal_uzunluk = r_dis - r_ic
    adim = iz_genisligi_mm + iz_araligi_mm

    # Bobin açısal genişliği (radyan)
    bobin_acisi = 2 * math.pi / kutup_sayisi

    toplam = 0
    for i in range(sarim_sayisi):
        # İç yay
        r_ic_i = r_ic + i * adim
        yay_ic = r_ic_i * bobin_acisi * (1 - 2 * i * adim / (r_dis - r_ic))
        if yay_ic < 0:
            yay_ic = r_ic_i * adim / r_ic_i  # minimum

        # Dış yay
        r_dis_i = r_dis - i * adim
        yay_dis = r_dis_i * bobin_acisi * (1 - 2 * i * adim / (r_dis - r_ic))
        if yay_dis < 0:
            yay_dis = r_dis_i * adim / r_dis_i

        # İki radyal bağlantı
        toplam += abs(yay_ic) + abs(yay_dis) + 2 * radyal_uzunluk

    return toplam


def bobin_sayisi_hesapla(kutup_sayisi, faz_sayisi):
    """
    Toplam bobin sayısı.
    Eksenel akılı PCB'de genellikle kutup_sayisi ile aynı veya
    3/4 * kutup_sayisi (fractional slot) olabilir.
    Yaygın: bobin_sayisi = kutup_sayisi (1 bobin/kutup, 3 faza dağıtılır)
    veya bobin_sayisi = faz_sayisi * (kutup_sayisi // faz_sayisi)
    """
    return kutup_sayisi  # Her kutup için bir bobin, faz başına kutup_sayisi/faz_sayisi


def faz_basina_bobin(kutup_sayisi, faz_sayisi):
    """Her faza düşen bobin sayısı."""
    return kutup_sayisi // faz_sayisi


def geometri_ozeti(tasarim):
    """
    Tasarım parametrelerinden geometrik özet hesaplar.
    tasarim: JeneratorTasarim nesnesi
    Döndürür: dict
    """
    r = tasarim.rotor
    s = tasarim.stator
    h = tasarim.hava_araligi
    w = tasarim.sargi

    r_ort_mm = ortalama_yaricap(r.ic_cap_mm, r.dis_cap_mm)
    l_aktif_mm = aktif_uzunluk(r.ic_cap_mm, r.dis_cap_mm)
    tau_p_mm = kutup_adimi(r.ic_cap_mm, r.dis_cap_mm, r.kutup_sayisi)
    w_m_mm = miknatıs_genisligi(tau_p_mm, r.miknatıs_ark_derece)
    A_m = miknatıs_alani(r.ic_cap_mm, r.dis_cap_mm, r.kutup_sayisi, r.miknatıs_ark_derece)
    g_toplam_mm = toplam_hava_araligi(h.mekanik_aralik_mm, s.pcb_kalinlik_mm)

    n_bobin = bobin_sayisi_hesapla(r.kutup_sayisi, tasarim.spec.faz_sayisi)
    n_faz_bobin = faz_basina_bobin(r.kutup_sayisi, tasarim.spec.faz_sayisi)

    # İz uzunluğu hesabı
    iz_uzunlugu_mm = pcb_iz_uzunlugu_bobin(
        s.ic_cap_mm, s.dis_cap_mm, r.kutup_sayisi, tasarim.spec.faz_sayisi,
        w.sarim_sayisi_bobin, s.iz_genisligi_mm, s.iz_araligi_mm
    )

    return {
        "ortalama_yaricap_mm": r_ort_mm,
        "aktif_uzunluk_mm": l_aktif_mm,
        "kutup_adimi_mm": tau_p_mm,
        "miknatıs_genisligi_mm": w_m_mm,
        "miknatıs_alani_m2": A_m,
        "toplam_hava_araligi_mm": g_toplam_mm,
        "toplam_bobin_sayisi": n_bobin,
        "faz_basina_bobin": n_faz_bobin,
        "iz_uzunlugu_bobin_mm": iz_uzunlugu_mm,
    }
