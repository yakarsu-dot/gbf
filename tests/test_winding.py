"""Sargı modülü testleri."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from pmbg.winding import (
    sargi_faktoru_pcb, faz_basina_seri_sarim,
    iz_direnci, faz_direnci
)


class TestSargi(unittest.TestCase):

    def test_sargi_faktoru_aralik(self):
        """Sargı faktörü 0.7 - 1.0 aralığında olmalı."""
        k_w, k_d, k_p = sargi_faktoru_pcb(16, 3)
        self.assertGreater(k_w, 0.7)
        self.assertLessEqual(k_w, 1.0)

    def test_sargi_faktoru_bilesenleri(self):
        """k_w = k_d * k_p olmalı."""
        k_w, k_d, k_p = sargi_faktoru_pcb(12, 3)
        self.assertAlmostEqual(k_w, k_d * k_p, places=6)

    def test_faz_basina_seri_sarim(self):
        # 16 kutup, 3 faz, 8 sarım/bobin, 2 paralel, 6 katman
        # bobin_faz = 16//3 = 5, N_ph = (5 * 8 * 6) // 2 = 120
        N = faz_basina_seri_sarim(16, 3, 8, 2, 6)
        self.assertEqual(N, 120)

    def test_iz_direnci_pozitif(self):
        R = iz_direnci(1000, 5.0, 0.14, 75)
        self.assertGreater(R, 0)

    def test_iz_direnci_kalinlik_etkisi(self):
        """Daha kalın bakır -> daha düşük direnç."""
        R_ince = iz_direnci(1000, 5.0, 0.035, 75)
        R_kalin = iz_direnci(1000, 5.0, 0.14, 75)
        self.assertGreater(R_ince, R_kalin)

    def test_faz_direnci_paralel_etkisi(self):
        """Daha fazla paralel kol -> daha düşük direnç."""
        R1 = faz_direnci(500, 5.0, 0.14, 16, 3, 6, 1, 75)
        R2 = faz_direnci(500, 5.0, 0.14, 16, 3, 6, 2, 75)
        self.assertGreater(R1, R2)


if __name__ == "__main__":
    unittest.main()
