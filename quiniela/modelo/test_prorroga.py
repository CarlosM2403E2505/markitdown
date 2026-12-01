import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prorroga import uno_x_dos_120, _matriz
import numpy as np


class TestProrroga(unittest.TestCase):
    def test_suma_uno(self):
        self.assertAlmostEqual(sum(uno_x_dos_120(1.4, 1.1)), 1.0, places=9)

    def test_x_baja_con_prorroga(self):
        M = _matriz(1.4, 1.1); i, j = np.indices(M.shape)
        px90 = M[i == j].sum()
        p = uno_x_dos_120(1.4, 1.1)
        self.assertLess(p[1], px90 * 0.8)   # la prórroga rompe parte de los empates
        self.assertGreater(p[1], px90 * 0.4)


if __name__ == "__main__":
    unittest.main()
