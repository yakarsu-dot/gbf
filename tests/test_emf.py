"""EMK modülü testleri."""
import math
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from pmbg.emf import (
    elektriksel_frekans, faz_emk, hat_gerilimi,
    hat_gerilimi_yuklu, thd_hesapla
)
import numpy as np


class TestEMK(unittest.TestCase):

    def test_elektriksel_frekans(self):
        # f = p * n / 60 = 8 * 300 / 60 = 40 Hz
        f = elektriksel_frekans(300, 8)
        self.assertAlmostEqual(f, 40.0)

    def test_faz_emk_formul(self):
        """E = 4.44 * f * N * k_w * Phi kontrolü."""
        f = 40
        N = 120
        k_w = 0.93
        Phi = 3e-3
        E = faz_emk(f, N, k_w, Phi)
        beklenen = 4.44 * f * N * k_w * Phi
        self.assertAlmostEqual(E, beklenen, places=4)

    def test_hat_gerilimi_yildiz(self):
        """Yıldız bağlantı: V_LL = sqrt(3) * E_ph."""
        E_ph = 50
        V_LL = hat_gerilimi(E_ph, "yildiz")
        self.assertAlmostEqual(V_LL, math.sqrt(3) * E_ph, places=4)

    def test_hat_gerilimi_ucgen(self):
        """Üçgen bağlantı: V_LL = E_ph."""
        E_ph = 50
        V_LL = hat_gerilimi(E_ph, "ucgen")
        self.assertAlmostEqual(V_LL, E_ph, places=4)

    def test_hat_gerilimi_yuklu_daha_dusuk(self):
        """Yük altı gerilim < boşta gerilim."""
        E_ph = 50
        V_yuklu = hat_gerilimi_yuklu(E_ph, 5, 1.0, "yildiz")
        V_bosta = hat_gerilimi(E_ph, "yildiz")
        self.assertLess(V_yuklu, V_bosta)

    def test_thd_saf_sinus(self):
        """Saf sinüs dalga THD ≈ 0 olmalı."""
        t = np.linspace(0, 2 * np.pi, 1000, endpoint=False)
        dalga = np.sin(t)
        thd = thd_hesapla(dalga)
        self.assertLess(thd, 1.0)  # %1'den az


if __name__ == "__main__":
    unittest.main()
