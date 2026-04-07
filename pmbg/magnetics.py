"""
Eksenel akılı PCB jeneratör manyetik devre hesaplamaları.
Coreless (demir çekirdeksiz) tasarım - iki rotor, PCB stator.
"""
import math
from pmbg.utils import MU_0, mm_to_m


def hava_araligi_aki_yogunlugu(Br, miknatıs_kalinlik_mm, mu_rec,
                                toplam_hava_araligi_mm):
    """
    Hava aralığı ortalama akı yoğunluğu (T).

    Coreless (demir çekirdeksiz) eksenel akı topolojisi:
    İki karşılıklı mıknatıs (N-S eşleşmesi) arasında PCB stator.

    B_g = Br * (2 * l_m / mu_rec) / (2 * l_m / mu_rec + g_toplam)

    İki mıknatıs toplam 2*l_m kalınlık sağlar.
    g_toplam = mekanik boşluklar + PCB kalınlığı
    """
    l_m = mm_to_m(miknatıs_kalinlik_mm)
    g = mm_to_m(toplam_hava_araligi_mm)

    B_g = Br * (2 * l_m / mu_rec) / (2 * l_m / mu_rec + g)
    return B_g


def tepe_aki_yogunlugu(B_g_ort, miknatıs_ark_orani=None):
    """
    Akı yoğunluğu tepe değeri.
    Trapez dalga formu varsayımı ile tepe ≈ B_g_ort / (alpha_p * 2/pi)
    Basitleştirilmiş: B_peak ≈ B_g_ort * pi / 2 (sinüsoidal temel bileşen için)
    Ancak coreless'ta dağılım daha düzgün, B_peak ≈ 1.1 * B_g
    """
    return B_g_ort * 1.1


def kutup_basina_aki(B_g, miknatıs_alani_m2):
    """
    Kutup başına manyetik akı (Wb).
    Phi_p = B_g * A_m
    A_m: tek bir mıknatısın yüzey alanı
    """
    return B_g * miknatıs_alani_m2


def aki_yogunlugu_dagilimi(B_g, miknatıs_ark_derece, aci_dizisi_derece):
    """
    Akı yoğunluğunun açısal dağılımı (basitleştirilmiş trapez model).

    Parametreler:
        B_g: Ortalama akı yoğunluğu (T)
        miknatıs_ark_derece: Mıknatıs ark açısı (elektriksel derece)
        aci_dizisi_derece: Açı dizisi (elektriksel derece)

    Döndürür: B(theta) dizisi
    """
    import numpy as np

    theta = np.array(aci_dizisi_derece)
    B = np.zeros_like(theta, dtype=float)
    alpha = miknatıs_ark_derece / 2  # Yarı ark

    for i, t in enumerate(theta):
        # Periyodik: 0-360 aralığına normalize et
        t_norm = t % 360
        if t_norm > 180:
            t_norm -= 360

        t_abs = abs(t_norm)
        if t_abs <= alpha:
            B[i] = B_g
        elif t_abs <= 180 - alpha:
            # Geçiş bölgesi - doğrusal azalma
            gecis = 10  # derece, kenar yumuşatma
            if t_abs <= alpha + gecis:
                B[i] = B_g * (1 - (t_abs - alpha) / gecis)
            else:
                B[i] = 0
        else:
            # Ters kutup
            if t_abs >= 180 - alpha:
                B[i] = -B_g
    return B


def back_iron_aki(Phi_p, disk_kalinlik_mm, ic_cap_mm, dis_cap_mm):
    """
    Back-iron (çelik disk) akı yoğunluğu kontrolü.
    B_bi = Phi_p / (2 * t_bi * L_radyal)
    Back-iron doymaması için B_bi < 1.5 T olmalı.
    """
    t_bi = mm_to_m(disk_kalinlik_mm)
    L_r = mm_to_m((dis_cap_mm - ic_cap_mm) / 2)

    if t_bi == 0 or L_r == 0:
        return float('inf')

    B_bi = Phi_p / (2 * t_bi * L_r)
    return B_bi


def manyetik_ozet(tasarim, geometri):
    """
    Tam manyetik devre hesabı.

    Parametreler:
        tasarim: JeneratorTasarim nesnesi
        geometri: geometri_ozeti() çıktısı

    Döndürür: dict
    """
    r = tasarim.rotor
    mag = tasarim.miknatıs_ozellikleri

    B_g = hava_araligi_aki_yogunlugu(
        Br=mag["Br"],
        miknatıs_kalinlik_mm=r.miknatıs_kalinlik_mm,
        mu_rec=mag["mu_rec"],
        toplam_hava_araligi_mm=geometri["toplam_hava_araligi_mm"]
    )

    B_peak = tepe_aki_yogunlugu(B_g)

    Phi_p = kutup_basina_aki(B_g, geometri["miknatıs_alani_m2"])

    B_bi = back_iron_aki(
        Phi_p, r.disk_kalinlik_mm, r.ic_cap_mm, r.dis_cap_mm
    )

    # Doyma uyarısı
    doyma_uyarisi = None
    if B_bi > 1.5:
        doyma_uyarisi = (
            f"UYARI: Back-iron akı yoğunluğu {B_bi:.2f} T > 1.5 T! "
            f"Disk kalınlığını artırın."
        )

    return {
        "B_g_ortalama_T": B_g,
        "B_g_tepe_T": B_peak,
        "Phi_kutup_Wb": Phi_p,
        "B_back_iron_T": B_bi,
        "doyma_uyarisi": doyma_uyarisi,
    }
