"""Manyetik devre modülü testleri."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from pmbg.magnetics import (
    hava_araligi_aki_yogunlugu, tepe_aki_yogunlugu,
    kutup_basina_aki, back_iron_aki
)


class TestManyetik(unittest.TestCase):

    def test_hava_araligi_aki_yogunlugu_temel(self):
        """Basit test: mıknatıs kalın, aralık ince -> B_g ≈ Br"""
        B_g = hava_araligi_aki_yogunlugu(
            Br=1.30, miknatıs_kalinlik_mm=100,
            mu_rec=1.05, toplam_hava_araligi_mm=0.1
        )
        # Çok kalın mıknatıs, çok ince aralık -> B_g yaklaşık Br
        self.assertAlmostEqual(B_g, 1.30, places=1)

    def test_hava_araligi_aki_yogunlugu_oransal(self):
        """Daha kalın mıknatıs -> daha yüksek B_g."""
        B_g1 = hava_araligi_aki_yogunlugu(1.30, 5, 1.05, 5.0)
        B_g2 = hava_araligi_aki_yogunlugu(1.30, 10, 1.05, 5.0)
        self.assertGreater(B_g2, B_g1)

    def test_hava_araligi_daha_buyuk_aralik_daha_dusuk_Bg(self):
        """Daha büyük hava aralığı -> daha düşük B_g."""
        B_g1 = hava_araligi_aki_yogunlugu(1.30, 10, 1.05, 3.0)
        B_g2 = hava_araligi_aki_yogunlugu(1.30, 10, 1.05, 10.0)
        self.assertGreater(B_g1, B_g2)

    def test_tepe_aki_yogunlugu(self):
        B_peak = tepe_aki_yogunlugu(0.8)
        self.assertAlmostEqual(B_peak, 0.88, places=2)

    def test_kutup_basina_aki(self):
        Phi = kutup_basina_aki(0.8, 30e-4)  # 30 cm² = 30e-4 m²
        self.assertAlmostEqual(Phi, 0.8 * 30e-4, places=6)

    def test_back_iron_normal(self):
        B_bi = back_iron_aki(3e-3, 12, 120, 300)
        self.assertGreater(B_bi, 0)
        self.assertLess(B_bi, 3.0)  # Makul aralıkta

    def test_varsayilan_tasarim_Bg(self):
        """Varsayılan tasarım parametreleriyle B_g kontrolü."""
        B_g = hava_araligi_aki_yogunlugu(
            Br=1.28, miknatıs_kalinlik_mm=10,
            mu_rec=1.05, toplam_hava_araligi_mm=5.4
        )
        # Beklenen: 0.8-1.1 T aralığında
        self.assertGreater(B_g, 0.7)
        self.assertLess(B_g, 1.3)


if __name__ == "__main__":
    unittest.main()
