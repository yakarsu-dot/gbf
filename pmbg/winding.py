"""
PCB sargı konfigürasyonu ve sargı faktörleri.
Eksenel akılı, bobinsiz PCB jeneratör için.
"""
import math


def sargi_faktoru_pcb(kutup_sayisi, faz_sayisi):
    """
    PCB sargı faktörü.

    PCB statorlarda bobinler genellikle konsantre sargı şeklinde,
    her bobin bir kutbun altında yer alır.
    Konsantre sargı için k_w ≈ 0.866 (120° yayılma, 3 faz)
    veya k_w ≈ 0.966 (dağıtılmış yaklaşık)

    Basitleştirilmiş hesap: PCB spiral bobinlerde
    k_w = sin(pi / (2 * faz_sayisi)) * (kutup oranı düzeltmesi)
    """
    # Konsantre sargı, tam adım için
    # k_d (dağılım faktörü) ≈ 1.0 (konsantre)
    # k_p (adım faktörü) ≈ sin(pi/(2*m)) * düzeltme
    # 3 faz konsantre sargı için tipik: 0.866
    q = kutup_sayisi / (faz_sayisi * 2)  # kutup başına faz başına oluk

    if q == 1:
        # Tam oluk sargı
        k_d = 1.0
    else:
        # Kesirli oluk
        alpha = math.pi / (faz_sayisi * q)
        if q * math.sin(alpha / 2) != 0:
            k_d = math.sin(q * alpha / 2) / (q * math.sin(alpha / 2))
        else:
            k_d = 1.0

    # PCB bobinlerde adım faktörü - bobinler kutup genişliğine yakın
    k_p = 0.966  # Tipik PCB spiral bobin için

    k_w = k_d * k_p
    return k_w, k_d, k_p


def faz_basina_seri_sarim(kutup_sayisi, faz_sayisi, sarim_sayisi_bobin,
                           paralel_kol, katman_sayisi):
    """
    Faz başına toplam seri sarım sayısı.

    N_ph = (bobin_faz * sarim_bobin * katman) / paralel_kol

    PCB'de her katman aynı bobini tekrarlar ve seri bağlanabilir.
    """
    bobin_faz = kutup_sayisi // faz_sayisi
    N_ph = (bobin_faz * sarim_sayisi_bobin * katman_sayisi) // paralel_kol
    return N_ph


def iz_direnci(iz_uzunlugu_mm, iz_genisligi_mm, bakir_kalinlik_mm,
               sicaklik=75):
    """
    Tek bir PCB iz katmanının direnci (ohm).

    R = rho * L / A
    A = iz_genisligi * bakir_kalinlik
    """
    from pmbg.utils import mm_to_m, resistivity_at_temp, RHO_COPPER

    rho = resistivity_at_temp(RHO_COPPER, sicaklik)
    L = mm_to_m(iz_uzunlugu_mm)
    A = mm_to_m(iz_genisligi_mm) * mm_to_m(bakir_kalinlik_mm)

    if A == 0:
        return float('inf')

    return rho * L / A


def faz_direnci(iz_uzunlugu_bobin_mm, iz_genisligi_mm, bakir_kalinlik_mm,
                kutup_sayisi, faz_sayisi, katman_sayisi, paralel_kol,
                sicaklik=75):
    """
    Faz başına toplam direnç (ohm).

    Her fazda bobin_faz adet bobin var, her bobin katman_sayisi katmanda.
    Katmanlar seri bağlı, paralel kollar paralel.

    R_faz = (bobin_faz * R_bobin_katman * katman_sayisi) / paralel_kol²
    """
    R_bobin = iz_direnci(iz_uzunlugu_bobin_mm, iz_genisligi_mm,
                         bakir_kalinlik_mm, sicaklik)

    bobin_faz = kutup_sayisi // faz_sayisi
    R_faz = (bobin_faz * R_bobin * katman_sayisi) / (paralel_kol ** 2)
    return R_faz


def sargi_ozeti(tasarim, geometri):
    """
    Sargı hesap özeti.

    Parametreler:
        tasarim: JeneratorTasarim nesnesi
        geometri: geometri_ozeti() çıktısı

    Döndürür: dict
    """
    r = tasarim.rotor
    s = tasarim.stator
    w = tasarim.sargi
    bakir = tasarim.bakir_ozellikleri

    k_w, k_d, k_p = sargi_faktoru_pcb(r.kutup_sayisi, tasarim.spec.faz_sayisi)

    N_ph = faz_basina_seri_sarim(
        r.kutup_sayisi, tasarim.spec.faz_sayisi,
        w.sarim_sayisi_bobin, w.paralel_kol, s.katman_sayisi
    )

    R_faz = faz_direnci(
        geometri["iz_uzunlugu_bobin_mm"],
        s.iz_genisligi_mm,
        bakir["kalinlik_mm"],
        r.kutup_sayisi, tasarim.spec.faz_sayisi,
        s.katman_sayisi, w.paralel_kol
    )

    # Akım kapasitesi kontrolü
    A_iz = s.iz_genisligi_mm * bakir["kalinlik_mm"]  # mm²
    max_akim_A = bakir["max_akim_dis_A_mm"] * s.iz_genisligi_mm

    return {
        "sargi_faktoru": k_w,
        "dagilim_faktoru": k_d,
        "adim_faktoru": k_p,
        "faz_basina_seri_sarim": N_ph,
        "faz_direnci_ohm": R_faz,
        "iz_kesit_alani_mm2": A_iz,
        "max_akim_A": max_akim_A,
    }
