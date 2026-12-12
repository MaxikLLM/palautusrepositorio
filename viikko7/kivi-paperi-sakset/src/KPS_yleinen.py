from tuomari import Tuomari
from tekoaly import Tekoaly

class KiviPaperiSakset:
    def __init__(self):
        self._tekoaly = Tekoaly()

    def pelaa(self):
        tuomari = Tuomari()

        ekan_siirto = self._ensimmaisen_siirto()
        tokan_siirto = self._toisen_siirto(ekan_siirto)

        while self._onko_ok_siirto(ekan_siirto) and self._onko_ok_siirto(tokan_siirto):
            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

            ekan_siirto = self._ensimmaisen_siirto()
            tokan_siirto = self._toisen_siirto(ekan_siirto)


        print("Kiitos")
        print(tuomari)

    def _ensimmaisen_siirto(self):
        return input("Ensimmaisen pelajan siirto: ")

    def _toisen_siirto(self, ekan_siirto):
        return input("Toisen pelajan siirto: ")

    def _tietokone_siirto(self, tekoaly):
        siirto = self._tekoaly.anna_siirto()

        print(f"Tietokone valitsi: {siirto}")

        return siirto

    
    def _onko_ok_siirto(self, siirto):
        return siirto in ("k", "p", "s")