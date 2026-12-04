# Kyselykieli

Kyselykielellä voi valita pelaajia kirjoittamalla ehdot merkkijonona.
`parse()` palauttaa matcher-olion, jota voi käyttää `Statistics.matches()`-metodissa:

```python
from query_parser import parse

# stats on aiemmin luotu Statistics-olio.
matcher = parse("team = NYR and goals >= 10 and goals < 20")
for player in stats.matches(matcher):
    print(player)
```

Esimerkki valitsee NYR:n pelaajat, joilla on vähintään 10 mutta alle 20 maalia.
Täysi käyttöesimerkki on tiedostossa [src/index.py](src/index.py).

## Syntaksi

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = joukkue` | Pelaajan joukkue on annettu joukkue. | `team = NYR` |
| `attribuutti >= luku` | Pelaajan arvo on vähintään luku. | `goals >= 10` |
| `attribuutti < luku` | Pelaajan arvo on pienempi kuin luku. | `assists < 20` |

Numeeriset attribuutit ovat `goals`, `assists` ja `points`. `points` on maalien
ja syöttöjen summa. Luvut ovat kokonaislukuja, joiden edessä voi olla `+` tai
`-`, esimerkiksi `goals >= -1`. Joukkueen nimi kirjoitetaan ilman lainausmerkkejä:
se alkaa ASCII-kirjaimella tai alaviivalla ja voi lisäksi sisältää numeroita
ja alaviivoja. Nimet `and` ja `or` on varattu operaattoreille. Joukkueiden
arvoja verrataan täsmälleen, joten kirjainkoolla on merkitystä. Myös kenttien
nimet sekä `and` ja `or` kirjoitetaan pienillä kirjaimilla.

Välilyönnit operaattorien ja sulkeiden ympärillä ovat valinnaisia:
`team=NYR and goals>=10` on kelvollinen kysely.

### Ehtojen yhdistäminen

- `and`: kaikkien yhdistettyjen ehtojen on täytyttävä.
- `or`: vähintään yhden yhdistetyn ehdon on täytyttävä.
- `and` sitoo vahvemmin kuin `or`. Sulkeilla voi muuttaa ryhmittelyä, ja
  sulkeita voi myös sisäkkäistää.

Esimerkiksi:

```text
team = NYR or team = PHI and goals >= 20
```

Tämä tarkoittaa `team = NYR or (team = PHI and goals >= 20)`: kaikki NYR:n
pelaajat kelpaavat, mutta PHI:n pelaajilta vaaditaan vähintään 20 maalia.
Sen sijaan `(team = NYR or team = PHI) and goals >= 20` vaatii vähintään
20 maalia kummankin joukkueen pelaajilta.

Seuraava kaavio havainnollistaa ensimmäisen kyselyn loogista ryhmittelyä:

```mermaid
flowchart TD
    OR["or"] --> NYR["team = NYR"]
    OR --> AND["and"]
    AND --> PHI["team = PHI"]
    AND --> GOALS["goals >= 20"]
```

Tyhjä tai virheellinen kysely, tuntematon attribuutti ja väärä operaattori
aiheuttavat `ValueError`-poikkeuksen. Esimerkiksi `goals = 10` ei ole tuettu:
lukuarvoille käytetään vain operaattoreita `>=` ja `<`.

## Toteutus

```mermaid
flowchart LR
    TEXT["Kyselymerkkijono"] --> TOKEN["Tokenisointi"]
    TOKEN --> PARSER["Jäsennys: or, and, ehto ja sulkeet"]
    PARSER --> BUILDER["QueryBuilder"]
    BUILDER --> BUILD["build()"]
    BUILD --> MATCHER["Matcher-puu"]
    MATCHER --> FILTER["Statistics.matches()"]
    FILTER --> PLAYERS["Ehdot täyttävät pelaajat"]
```

1. [query_parser.py](src/query_parser.py) pilkkoo merkkijonon tokeneiksi ja
   jäsentää ne rekursiivisesti: ensin `or`-ryhmät, niiden sisällä `and`-ryhmät
   ja lopuksi yksittäiset ehdot tai sulkeissa olevat kyselyt. Tämä toteuttaa
   operaattorien etusijajärjestyksen.
2. Parseri muodostaa ehdot [QueryBuilder](src/matchers.py)-luokan metodeilla
   `plays_in`, `has_at_least` ja `has_fewer_than`. Ryhmittelyyn se käyttää
   `all_of`- ja `one_of`-metodeja.
3. `QueryBuilder.build()` muodostaa matcher-puun. `And` ja `Or` yhdistelevät
   ehtoja; `PlaysIn`, `HasAtLeast` ja `HasFewerThan` arvioivat yksittäiset
   ehdot. Oletusarvoinen `All`-matcher hyväksyy jokaisen pelaajan.
4. [Statistics.matches()](src/statistics.py) kutsuu matcher-puun
   `test(player)`-metodia jokaiselle ladatulle pelaajalle ja palauttaa
   ehdot täyttävät pelaajat.

Parseri ei siis toteuta pelaajien vertailulogiikkaa uudelleen, vaan rakentaa
olemassa olevia matchereita hyödyntävän kyselyn.