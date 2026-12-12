# Ohjeet agentille

## Projektin luonne

Tämä on Pythonilla toteutettu kivi-paperi-sakset-peli, jota hallitaan `uv`:lla.
Projektin aiempi toimiva koodi ja pelilogiikka on säilytettävä mahdollisimman laajasti.

## Tärkeimmät säännöt

- Älä muuta pelin toimintaa, käyttäjän valintoja tai voittosääntöjä ilman erillistä pyyntöä.
- Hyödynnä olemassa olevia luokkia ja metodeja.
- Tee pieniä, tarkoitukseen liittyviä muutoksia.
- Säilytä luokkien nykyinen vastuunjako:
  - `KiviPaperiSakset` ohjaa pelin kulkua.
  - `KPSPelaajaVsPelaaja`, `KPSTekoaly` ja `KPSParempiTekoaly` toteuttavat eri pelimuodot.
  - `Tuomari` kirjaa tuloksen.
  - `Tekoaly` ja `TekoalyParannettu` valitsevat tekoälyn siirrot.
- Älä lisää riippuvuuksia, ellei niitä nimenomaisesti tarvita.
- Älä tee muutoksia `kivi-paperi-sakset-original`-hakemistoon.

## Koodin muuttaminen

- Noudata projektissa jo käytössä olevaa tyyliä ja yksinkertaista Python-koodia.
- Käytä suomenkielisiä nimiä vain siinä määrin kuin ne sopivat olemassa olevaan koodikantaan.
- Älä tee suurempia uudelleenjärjestelyjä, jos ongelma voidaan korjata pienemmällä muutoksella.
- Pura toistuvaa koodia vain, kun se parantaa selkeyttä ja säilyttää nykyisen toiminnan.
- Lisää tai päivitä testit, jos projektiin lisätään testit tai muutos vaikuttaa pelilogiikkaan.

## Pelin hyväksyttävät siirrot

Hyväksyttyjä siirtoja ovat `k`, `p` ja `s`. Kaikki muut siirrot päättävät pelin olemassa olevan
käytännön mukaisesti. Voittosäännöt ovat:

- kivi voittaa sakset
- sakset voittavat paperin
- paperi voittaa kiven

## Työnkulku

1. Tutki asiaan liittyvät tiedostot ennen muutosten tekemistä.
2. Suunnittele mahdollisimman pieni muutos.
3. Tee muutos.
4. Tarkista muutosten vaikutukset pelin eri pelimuotoihin.
5. Aja sovellus ja varmista, että se käynnistyy.

## Komennot

Asenna ja päivitä riippuvuudet sekä virtuaaliympäristö:

```bash
uv sync
```

Käynnistä peli:

```bash
uv run src/index.py
```

Käynnistä web-käyttöliittymä:

```bash
uv run src/web_app.py
```

Web-käyttöliittymä avautuu osoitteessa `http://127.0.0.1:5000`.

Suorita testit:

```bash
uv run python -m unittest discover -s tests
```

Suorita Robot Framework -testit (testisarja käynnistää web-sovelluksen itse):

```bash
uv run robotcode robot
```

Robot Framework -raportit luodaan hakemistoon `results/robot/`.

## Tarkistus

Ennen valmiiksi ilmoittamista varmista, että:

- projekti käynnistyy ilman virheitä;
- web-käyttöliittymä käynnistyy ja kaikki kolme pelimuotoa toimivat;
- Robot Framework -testit voi ajaa komennolla `uv run robotcode robot`;
- pelaaja vs. pelaaja toimii;
- pelaaja vs. perinteinen tekoäly toimii;
- pelaaja vs. parannettu tekoäly toimii;
- pisteiden ja tasapelien laskenta säilyy oikein;
- muutoksessa ei ole turhia tiedostomuutoksia.

