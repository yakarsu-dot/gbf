"""
Performans hesaplamaları.
Güç, verim, tork, gerilim regülasyonu.
"""
import math
import numpy as np
from pmbg.utils import rpm_to_rad_s
from pmbg.geometry import geometri_ozeti
from pmbg.magnetics import manyetik_ozet
from pmbg.winding import sargi_ozeti
from pmbg.emf import emk_ozeti, elektriksel_frekans, faz_emk, hat_gerilimi_yuklu
from pmbg.losses import kayip_ozeti
from pmbg.thermal import termal_ozet


def nominal_akim(guc_W, E_faz_V, faz_sayisi, guc_faktoru, baglanti="yildiz"):
    """
    Nominal faz akımı (A, RMS).

    Yıldız: I_ph = P / (m * V_ph * cos_phi)
            V_ph = E_ph (yaklaşık, boşta)
    Üçgen: I_ph = P / (m * V_ph * cos_phi) / sqrt(3)
    """
    if baglanti == "yildiz":
        I_ph = guc_W / (faz_sayisi * E_faz_V * guc_faktoru)
    else:
        I_ph = guc_W / (faz_sayisi * E_faz_V * guc_faktoru * math.sqrt(3))
    return I_ph


def elektromanyetik_tork(P_em_W, hiz_rpm):
    """
    Elektromanyetik tork (Nm).
    T = P / omega
    """
    omega = rpm_to_rad_s(hiz_rpm)
    if omega == 0:
        return 0
    return P_em_W / omega


def verim(P_cikis_W, kayiplar_dict):
    """
    Verim (%).
    eta = P_out / (P_out + P_losses) * 100
    """
    P_toplam_kayip = kayiplar_dict["toplam_kayip_W"]
    if P_cikis_W + P_toplam_kayip == 0:
        return 0
    return P_cikis_W / (P_cikis_W + P_toplam_kayip) * 100


def gerilim_regulasyonu(E_faz_V, V_faz_yuklu_V):
    """
    Gerilim regülasyonu (%).
    VR = (E_ph - V_ph) / V_ph * 100
    """
    if V_faz_yuklu_V == 0:
        return float('inf')
    return (E_faz_V - V_faz_yuklu_V) / V_faz_yuklu_V * 100


def cogging_tork_indeksi(kutup_sayisi):
    """
    Cogging tork indeksi.
    Coreless (bobinsiz) tasarımda cogging tork SIFIR'dır
    çünkü demir çekirdek yoktur.
    """
    return {
        "cogging_tork_Nm": 0.0,
        "aciklama": "Coreless (demir çekirdeksiz) tasarım: Cogging tork sıfır.",
    }


def performans_ozeti(tasarim, T_ortam=25):
    """
    Tam performans hesaplama zinciri.

    Parametreler:
        tasarim: JeneratorTasarim nesnesi
        T_ortam: Ortam sıcaklığı (°C)

    Döndürür: dict (tüm hesap sonuçları)
    """
    # 1. Geometri
    geo = geometri_ozeti(tasarim)

    # 2. Manyetik devre
    mag = manyetik_ozet(tasarim, geo)

    # 3. Sargı
    sar = sargi_ozeti(tasarim, geo)

    # 4. EMK
    emk = emk_ozeti(tasarim, geo, mag, sar)

    # 5. Nominal akım
    I_ph = nominal_akim(
        tasarim.spec.nominal_guc_W,
        emk["faz_emk_V"],
        tasarim.spec.faz_sayisi,
        tasarim.spec.guc_faktoru,
        tasarim.sargi.baglanti
    )

    # 6. Akım kapasitesi kontrolü
    akim_uyarisi = None
    if I_ph > sar["max_akim_A"]:
        akim_uyarisi = (
            f"UYARI: Nominal akım {I_ph:.2f} A > PCB iz kapasitesi {sar['max_akim_A']:.2f} A! "
            f"İz genişliğini veya bakır kalınlığını artırın."
        )

    # 7. Kayıplar
    kay = kayip_ozeti(tasarim, geo, mag, sar, I_ph)

    # 8. Verim
    eta = verim(tasarim.spec.nominal_guc_W, kay)

    # 9. Yük altı gerilim
    V_LL_yuklu = hat_gerilimi_yuklu(
        emk["faz_emk_V"], I_ph, sar["faz_direnci_ohm"],
        tasarim.sargi.baglanti
    )
    V_faz_yuklu = V_LL_yuklu / math.sqrt(3) if tasarim.sargi.baglanti == "yildiz" else V_LL_yuklu
    VR = gerilim_regulasyonu(emk["faz_emk_V"], V_faz_yuklu)

    # 10. Tork
    P_em = tasarim.spec.nominal_guc_W + kay["toplam_kayip_W"]
    T_em = elektromanyetik_tork(P_em, tasarim.spec.nominal_hiz_rpm)

    # 11. Termal
    termal = termal_ozet(tasarim, kay, T_ortam)

    # 12. Cogging tork
    cogging = cogging_tork_indeksi(tasarim.rotor.kutup_sayisi)

    return {
        "geometri": geo,
        "manyetik": mag,
        "sargi": sar,
        "emk": emk,
        "nominal_akim_A": I_ph,
        "akim_uyarisi": akim_uyarisi,
        "kayiplar": kay,
        "verim_yuzde": eta,
        "hat_gerilimi_yuklu_V": V_LL_yuklu,
        "gerilim_regulasyonu_yuzde": VR,
        "elektromanyetik_tork_Nm": T_em,
        "termal": termal,
        "cogging": cogging,
    }


def performans_hiz_taramasi(tasarim, hiz_aralik_rpm=None):
    """
    Farklı hızlarda performans taraması.

    Döndürür: dict of arrays (hız, güç, verim, gerilim, akım)
    """
    if hiz_aralik_rpm is None:
        hiz_aralik_rpm = np.linspace(50, 600, 50)

    sonuclar = {
        "hiz_rpm": [],
        "faz_emk_V": [],
        "hat_gerilimi_V": [],
        "guc_W": [],
        "verim_yuzde": [],
        "tork_Nm": [],
        "frekans_Hz": [],
    }

    geo = geometri_ozeti(tasarim)
    mag = manyetik_ozet(tasarim, geo)
    sar = sargi_ozeti(tasarim, geo)

    for hiz in hiz_aralik_rpm:
        f = elektriksel_frekans(hiz, tasarim.kutup_cifti)
        E_ph = faz_emk(f, sar["faz_basina_seri_sarim"],
                        sar["sargi_faktoru"], mag["Phi_kutup_Wb"])

        if E_ph < 0.1:
            continue

        # Akım nominal güçe göre (hız oranıyla ölçeklenir)
        oran = hiz / tasarim.spec.nominal_hiz_rpm
        I_ph = min(
            nominal_akim(tasarim.spec.nominal_guc_W * min(oran, 1),
                        E_ph, tasarim.spec.faz_sayisi,
                        tasarim.spec.guc_faktoru, tasarim.sargi.baglanti),
            sar["max_akim_A"]  # Akım limitli
        )

        P_out = tasarim.spec.faz_sayisi * E_ph * I_ph * tasarim.spec.guc_faktoru
        kay = kayip_ozeti(tasarim, geo, mag, sar, I_ph)
        eta = verim(P_out, kay) if P_out > 0 else 0

        P_em = P_out + kay["toplam_kayip_W"]
        T = elektromanyetik_tork(P_em, hiz) if hiz > 0 else 0

        V_LL = hat_gerilimi_yuklu(E_ph, I_ph, sar["faz_direnci_ohm"],
                                   tasarim.sargi.baglanti)

        sonuclar["hiz_rpm"].append(hiz)
        sonuclar["faz_emk_V"].append(E_ph)
        sonuclar["hat_gerilimi_V"].append(V_LL)
        sonuclar["guc_W"].append(P_out)
        sonuclar["verim_yuzde"].append(eta)
        sonuclar["tork_Nm"].append(T)
        sonuclar["frekans_Hz"].append(f)

    # numpy dizilerine dönüştür
    for k in sonuclar:
        sonuclar[k] = np.array(sonuclar[k])

    return sonuclar
