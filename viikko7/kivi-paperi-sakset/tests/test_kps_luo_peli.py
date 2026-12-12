import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from kps_luo_peli import luo_peli
from kps_parempi_tekoaly import KPSParempiTekoaly
from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from kps_tekoaly import KPSTekoaly


class PelinLuontiTest(unittest.TestCase):
    def test_tasmalliset_valinnat_luovat_oikeat_pelimuodot(self):
        pelimuodot = {
            "a": KPSPelaajaVsPelaaja,
            "b": KPSTekoaly,
            "c": KPSParempiTekoaly,
        }

        for valinta, pelimuoto in pelimuodot.items():
            with self.subTest(valinta=valinta):
                self.assertIsInstance(luo_peli(valinta), pelimuoto)

    def test_muut_valinnat_eivat_luo_pelia(self):
        for valinta in ("", "valinta", "xb", "ac"):
            with self.subTest(valinta=valinta):
                self.assertIsNone(luo_peli(valinta))


if __name__ == "__main__":
    unittest.main()
