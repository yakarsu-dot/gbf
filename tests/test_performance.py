"""Performans modülü testleri."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from pmbg.parameters import JeneratorTasarim
from pmbg.performance import (
    nominal_akim, elektromanyetik_tork, verim,
    gerilim_regulasyonu, cogging_tork_indeksi,
    performans_ozeti
)


class TestPerformans(unittest.TestCase):

    def test_nominal_akim(self):
        # I = P / (m * E * cos_phi) = 1000 / (3 * 50 * 0.95) = 7.02 A
        I = nominal_akim(1000, 50, 3, 0.95)
        self.assertAlmostEqual(I, 1000 / (3 * 50 * 0.95), places=2)

    def test_elektromanyetik_tork(self):
        # T = P / omega = 1000 / (300 * 2pi/60) = 31.83 Nm
        import math
        T = elektromanyetik_tork(1000, 300)
        omega = 300 * 2 * math.pi / 60
        self.assertAlmostEqual(T, 1000 / omega, places=2)

    def test_verim(self):
        # eta = 1000 / (1000 + 100) * 100 = 90.91 %
        eta = verim(1000, {"toplam_kayip_W": 100})
        self.assertAlmostEqual(eta, 90.91, places=1)

    def test_gerilim_regulasyonu(self):
        # VR = (50 - 45) / 45 * 100 = 11.11 %
        VR = gerilim_regulasyonu(50, 45)
        self.assertAlmostEqual(VR, 11.11, places=1)

    def test_cogging_tork_sifir(self):
        """Coreless tasarımda cogging tork sıfır."""
        c = cogging_tork_indeksi(16)
        self.assertEqual(c["cogging_tork_Nm"], 0.0)

    def test_performans_ozeti_calisir(self):
        """Tam hesaplama zinciri hatasız çalışmalı."""
        tasarim = JeneratorTasarim()
        sonuc = performans_ozeti(tasarim)

        # Temel kontroller
        self.assertIn("verim_yuzde", sonuc)
        self.assertGreater(sonuc["verim_yuzde"], 0)
        self.assertLess(sonuc["verim_yuzde"], 100)

        self.assertIn("nominal_akim_A", sonuc)
        self.assertGreater(sonuc["nominal_akim_A"], 0)

        self.assertIn("emk", sonuc)
        self.assertGreater(sonuc["emk"]["faz_emk_V"], 0)
        self.assertGreater(sonuc["emk"]["frekans_Hz"], 0)

    def test_verim_makul_aralikta(self):
        """1 kW PCB jeneratör verimi %50-99 aralığında olmalı."""
        tasarim = JeneratorTasarim()
        sonuc = performans_ozeti(tasarim)
        self.assertGreater(sonuc["verim_yuzde"], 50)
        self.assertLess(sonuc["verim_yuzde"], 99)


if __name__ == "__main__":
    unittest.main()
