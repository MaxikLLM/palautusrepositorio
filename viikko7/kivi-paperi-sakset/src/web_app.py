import os
import secrets

from flask import Flask, abort, redirect, render_template, request, session, url_for

from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tuomari import Tuomari


app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("KPS_SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

SIIRROT = {
    "k": ("Kivi", "✊"),
    "p": ("Paperi", "✋"),
    "s": ("Sakset", "✌"),
}
PELIMUODOT = {
    "pvp": "Pelaaja vastaan pelaaja",
    "ai": "Perinteinen tekoäly",
    "smart_ai": "Parannettu tekoäly",
}
VOITTOON_TARVITAAN = 3
JOHTO = 2


def _kirjaa_kierros(peli, ekan_siirto, tokan_siirto):
    tuomari = Tuomari()
    aiemmat_ekan_pisteet = peli["eka_pisteet"]
    aiemmat_tokan_pisteet = peli["toka_pisteet"]
    tuomari.ekan_pisteet = aiemmat_ekan_pisteet
    tuomari.tokan_pisteet = aiemmat_tokan_pisteet
    tuomari.tasapelit = peli["tasapelit"]
    tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)

    peli["eka_pisteet"] = tuomari.ekan_pisteet
    peli["toka_pisteet"] = tuomari.tokan_pisteet
    peli["tasapelit"] = tuomari.tasapelit
    peli["kierrokset"] += 1

    if ekan_siirto == tokan_siirto:
        tulos = "Tasapeli"
    elif tuomari.ekan_pisteet > aiemmat_ekan_pisteet:
        tulos = "Pelaaja 1 voitti kierroksen"
    else:
        tulos = "Pelaaja 2 voitti kierroksen"

    if peli["pelimuoto"] != "pvp":
        if tulos == "Pelaaja 1 voitti kierroksen":
            tulos = "Sinä voitit kierroksen"
        elif tulos == "Pelaaja 2 voitti kierroksen":
            tulos = "Tekoäly voitti kierroksen"

    peli["viimeisin_kierros"] = {
        "eka_siirto": ekan_siirto,
        "toka_siirto": tokan_siirto,
        "tulos": tulos,
    }

    if peli["eka_pisteet"] >= VOITTOON_TARVITAAN and (peli["eka_pisteet"] - peli["toka_pisteet"]) >= JOHTO:
        peli["valmis"] = True
        peli["voittaja"] = "Pelaaja 1"
    elif peli["toka_pisteet"] >= VOITTOON_TARVITAAN and (peli["toka_pisteet"] - peli["eka_pisteet"]) >= JOHTO:
        peli["valmis"] = True
        peli["voittaja"] = "Pelaaja 2"


@app.get("/")
def etusivu():
    return render_template("index.html", pelimuodot=PELIMUODOT)


@app.post("/uusi")
def uusi_peli():
    pelimuoto = request.form.get("pelimuoto")
    if pelimuoto not in PELIMUODOT:
        abort(400, description="Valitse olemassa oleva pelimuoto.")

    session["peli"] = {
        "pelimuoto": pelimuoto,
        "eka_pisteet": 0,
        "toka_pisteet": 0,
        "tasapelit": 0,
        "kierrokset": 0,
        "viimeisin_kierros": None,
        "ensimmainen_siirto": None,
        "tekoalyn_muisti": [],
        "valmis": False,
        "voittaja": None,
        "paattymisen_syy": None,
    }
    return redirect(url_for("peli"))


@app.get("/peli")
def peli():
    nykyinen = session.get("peli")
    if nykyinen is None:
        return redirect(url_for("etusivu"))

    pelimuoto = nykyinen["pelimuoto"]
    pelaajan_numero = (
        2 if pelimuoto == "pvp" and nykyinen["ensimmainen_siirto"] is not None else 1
    )
    pelaaja = "Pelaaja 2" if pelaajan_numero == 2 else "Pelaaja 1"
    if pelimuoto == "pvp":
        pelaaja1_nimi, pelaaja2_nimi = "Pelaaja 1", "Pelaaja 2"
    else:
        pelaaja1_nimi, pelaaja2_nimi = "Sinä", "Tekoäly"
    if nykyinen["voittaja"] is None:
        voittajan_teksti = None
    elif pelimuoto != "pvp" and nykyinen["voittaja"] == "Pelaaja 1":
        voittajan_teksti = "Sinä voitit!"
    elif pelimuoto != "pvp":
        voittajan_teksti = "Tekoäly voitti!"
    else:
        voittajan_teksti = nykyinen["voittaja"] + " voitti!"

    return render_template(
        "peli.html",
        peli=nykyinen,
        pelimuodon_nimi=PELIMUODOT[pelimuoto],
        pelaaja=pelaaja,
        pelaajan_numero=pelaajan_numero,
        pelaaja1_nimi=pelaaja1_nimi,
        pelaaja2_nimi=pelaaja2_nimi,
        voittajan_teksti=voittajan_teksti,
        siirrot=SIIRROT,
    )


@app.post("/siirto")
def siirto():
    nykyinen = session.get("peli")
    if nykyinen is None:
        return redirect(url_for("etusivu"))
    if nykyinen["valmis"]:
        return redirect(url_for("peli"))

    pelaajan_siirto = request.form.get("siirto")
    if pelaajan_siirto not in SIIRROT:
        abort(400, description="Valitse kivi, paperi tai sakset.")

    if nykyinen["pelimuoto"] == "pvp":
        if nykyinen["ensimmainen_siirto"] is None:
            nykyinen["ensimmainen_siirto"] = pelaajan_siirto
            session["peli"] = nykyinen
            return redirect(url_for("peli"))

        ekan_siirto = nykyinen["ensimmainen_siirto"]
        nykyinen["ensimmainen_siirto"] = None
        _kirjaa_kierros(nykyinen, ekan_siirto, pelaajan_siirto)
    else:
        ekan_siirto = pelaajan_siirto
        if nykyinen["pelimuoto"] == "ai":
            tekoaly = Tekoaly()
            for _ in range(nykyinen["kierrokset"] % 3):
                tekoaly.anna_siirto()
            tokan_siirto = tekoaly.anna_siirto()
        else:
            tekoaly = TekoalyParannettu(10)
            for aiempi_siirto in nykyinen["tekoalyn_muisti"]:
                tekoaly.aseta_siirto(aiempi_siirto)
            tokan_siirto = tekoaly.anna_siirto()
            tekoaly.aseta_siirto(ekan_siirto)
            nykyinen["tekoalyn_muisti"] = (
                nykyinen["tekoalyn_muisti"] + [ekan_siirto]
            )[-10:]

        _kirjaa_kierros(nykyinen, ekan_siirto, tokan_siirto)

    session["peli"] = nykyinen
    return redirect(url_for("peli"))


@app.post("/lopeta")
def lopeta_peli():
    nykyinen = session.get("peli")
    if nykyinen is None:
        return redirect(url_for("etusivu"))

    nykyinen["valmis"] = True
    nykyinen["ensimmainen_siirto"] = None
    nykyinen["paattymisen_syy"] = "Lopetit ottelun."
    session["peli"] = nykyinen
    return redirect(url_for("peli"))


if __name__ == "__main__":
    app.run(port=int(os.environ.get("KPS_PORT", "5000")))
