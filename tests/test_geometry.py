"""Geometri modülü testleri."""
import math
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from pmbg.geometry import (
    ortalama_yaricap, aktif_uzunluk, kutup_adimi,
    miknatıs_genisligi, miknatıs_alani, toplam_hava_araligi,
    faz_basina_bobin, bobin_sayisi_hesapla
)


class TestGeometri(unittest.TestCase):

    def test_ortalama_yaricap(self):
        # (120 + 300) / 4 = 105 mm
        self.assertAlmostEqual(ortalama_yaricap(120, 300), 105.0)

    def test_aktif_uzunluk(self):
        # (300 - 120) / 2 = 90 mm
        self.assertAlmostEqual(aktif_uzunluk(120, 300), 90.0)

    def test_kutup_adimi(self):
        # tau_p = 2 * pi * 105 / 16 = 41.23 mm
        tau = kutup_adimi(120, 300, 16)
        self.assertAlmostEqual(tau, 2 * math.pi * 105 / 16, places=1)

    def test_miknatıs_genisligi(self):
        # alpha_p = 150/180 = 0.833, w_m = 0.833 * 41.23 = 34.36
        tau = kutup_adimi(120, 300, 16)
        w_m = miknatıs_genisligi(tau, 150)
        self.assertAlmostEqual(w_m, tau * 150 / 180, places=1)

    def test_miknatıs_alani_pozitif(self):
        alan = miknatıs_alani(120, 300, 16, 150)
        self.assertGreater(alan, 0)

    def test_toplam_hava_araligi(self):
        # 2 * 1.5 + 2.4 = 5.4 mm
        self.assertAlmostEqual(toplam_hava_araligi(1.5, 2.4), 5.4)

    def test_bobin_sayisi(self):
        self.assertEqual(bobin_sayisi_hesapla(16, 3), 16)

    def test_faz_basina_bobin(self):
        self.assertEqual(faz_basina_bobin(16, 3), 5)
        self.assertEqual(faz_basina_bobin(12, 3), 4)


if __name__ == "__main__":
    unittest.main()
