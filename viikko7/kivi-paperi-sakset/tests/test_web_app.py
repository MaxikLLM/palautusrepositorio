import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from web_app import app


class WebAppTest(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def aloita_peli(self, pelimuoto="pvp"):
        return self.client.post("/uusi", data={"pelimuoto": pelimuoto})

    def valitse(self, siirto):
        return self.client.post("/siirto", data={"siirto": siirto})

    def test_etusivu_nayttaa_kaikki_pelimuodot(self):
        vastaus = self.client.get("/")

        self.assertEqual(vastaus.status_code, 200)
        self.assertIn(b"Pelaaja vastaan pelaaja", vastaus.data)
        self.assertIn(b"Perinteinen teko", vastaus.data)
        self.assertIn(b"Parannettu teko", vastaus.data)
        self.assertIn(b"kolmella voitolla ja kahden voiton johdolla", vastaus.data)

    def test_pvp_piilottaa_ensimmaisen_siirron(self):
        self.aloita_peli()
        self.valitse("k")

        vastaus = self.client.get("/peli")
        self.assertIn(b"Pelaaja 2, sinun vuorosi", vastaus.data)
        self.assertNotIn(b"Viimeisin kierros", vastaus.data)

        self.valitse("s")
        vastaus = self.client.get("/peli")
        self.assertIn(b"Pelaaja 1 voitti kierroksen", vastaus.data)
        self.assertIn(b">1<", vastaus.data)

    def test_tekoalymuodot_kirjaavat_kierroksen(self):
        tulokset = {
            "ai": "Tekoäly voitti kierroksen".encode(),
            "smart_ai": b"Tasapeli",
        }
        for pelimuoto, odotettu_tulos in tulokset.items():
            with self.subTest(pelimuoto=pelimuoto):
                self.aloita_peli(pelimuoto)
                self.valitse("k")
                vastaus = self.client.get("/peli")
                self.assertIn(b"Viimeisin kierros", vastaus.data)
                self.assertIn(odotettu_tulos, vastaus.data)

    def test_parannettu_tekoaly_sailyttaa_muistin_kierrosten_valilla(self):
        self.aloita_peli("smart_ai")
        self.valitse("k")
        self.valitse("p")

        with self.client.session_transaction() as tila:
            self.assertEqual(tila["peli"]["tekoalyn_muisti"], ["k", "p"])

    def test_kolme_voittoa_kahden_johdolla_paataa_ottelun(self):
        self.aloita_peli()
        with self.client.session_transaction() as tila:
            peli = tila["peli"]
            peli["eka_pisteet"] = 2
            peli["toka_pisteet"] = 1
            tila["peli"] = peli

        self.valitse("k")
        self.valitse("s")
        vastaus = self.client.get("/peli")

        self.assertIn(b"Pelaaja 1 voitti!", vastaus.data)
        self.assertIn(b"Uusintaottelu", vastaus.data)

    def test_kaksi_voittoa_kahden_johdolla_ei_paata_ottelua(self):
        self.aloita_peli()
        with self.client.session_transaction() as tila:
            peli = tila["peli"]
            peli["eka_pisteet"] = 1
            tila["peli"] = peli

        self.valitse("k")
        self.valitse("s")
        vastaus = self.client.get("/peli")
        self.assertNotIn(b"Ottelun voittaja", vastaus.data)
        self.assertIn(b"Kierros 2", vastaus.data)

        self.valitse("k")
        self.valitse("s")
        vastaus = self.client.get("/peli")
        self.assertIn(b"Pelaaja 1 voitti!", vastaus.data)

    def test_kolme_voittoa_yhden_johdolla_jatkaa_ottelua(self):
        self.aloita_peli()
        with self.client.session_transaction() as tila:
            peli = tila["peli"]
            peli["eka_pisteet"] = 2
            peli["toka_pisteet"] = 2
            peli["kierrokset"] = 4
            tila["peli"] = peli

        self.valitse("k")
        self.valitse("s")
        vastaus = self.client.get("/peli")
        self.assertNotIn(b"Ottelun voittaja", vastaus.data)
        self.assertIn(b"Kierros 6", vastaus.data)

        self.valitse("k")
        self.valitse("s")
        vastaus = self.client.get("/peli")
        self.assertIn(b"Pelaaja 1 voitti!", vastaus.data)

    def test_toisen_pelaajan_kolmen_voiton_johto_paataa_ottelun(self):
        self.aloita_peli()
        with self.client.session_transaction() as tila:
            peli = tila["peli"]
            peli["eka_pisteet"] = 1
            peli["toka_pisteet"] = 2
            tila["peli"] = peli

        self.valitse("s")
        self.valitse("k")
        vastaus = self.client.get("/peli")
        self.assertIn(b"Pelaaja 2 voitti!", vastaus.data)

    def test_tasapeli_ei_kerrytä_voittoa(self):
        self.aloita_peli()
        with self.client.session_transaction() as tila:
            peli = tila["peli"]
            peli["eka_pisteet"] = 4
            peli["toka_pisteet"] = 4
            tila["peli"] = peli

        self.valitse("k")
        self.valitse("k")
        vastaus = self.client.get("/peli")

        self.assertIn(b"Tasapeli", vastaus.data)
        self.assertNotIn(b"Ottelun voittaja", vastaus.data)

    def test_pelin_voi_lopettaa_manuaalisesti(self):
        self.aloita_peli()
        vastaus = self.client.post("/lopeta")

        self.assertEqual(vastaus.status_code, 302)
        self.assertIn(b"Lopetit ottelun.", self.client.get("/peli").data)

    def test_uusintaottelu_nollaa_tuloksen_sailyttaen_pelimuodon(self):
        self.aloita_peli("smart_ai")
        with self.client.session_transaction() as tila:
            peli = tila["peli"]
            peli["eka_pisteet"] = 5
            peli["tasapelit"] = 2
            peli["valmis"] = True
            peli["voittaja"] = "Pelaaja 1"
            tila["peli"] = peli

        valmis = self.client.get("/peli")
        self.assertIn(b"Uusintaottelu", valmis.data)
        self.assertIn(b'name="pelimuoto" value="smart_ai"', valmis.data)

        vastaus = self.client.post("/uusi", data={"pelimuoto": "smart_ai"})

        self.assertEqual(vastaus.status_code, 302)
        vastaus = self.client.get("/peli")
        self.assertIn("Parannettu tekoäly".encode(), vastaus.data)
        self.assertIn(b"Kierros 1", vastaus.data)
        self.assertNotIn(b"Ottelun voittaja", vastaus.data)
        self.assertEqual(
            vastaus.data.count(b'class="score-number">0</strong>'),
            2,
        )
        self.assertIn(b'Tasapelit <strong>0</strong>', vastaus.data)

    def test_tuntematon_siirto_hylataan(self):
        self.aloita_peli()

        self.assertEqual(self.valitse("x").status_code, 400)


if __name__ == "__main__":
    unittest.main()
