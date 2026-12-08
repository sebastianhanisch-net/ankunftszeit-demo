"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier.

Ein Verdikt ist eine reine Funktion (Art, Text) und bekommt Zeilen oder Ergebnisse, nicht Zufalls-Seeds. Damit prüft der Test die Grenzen und jede genannte Zahl direkt."""

from fractions import Fraction as Fr

import numpy as np

import akz_evaluation as E
import akz_formeln as FM
import akz_maut as M
import akz_typen as T


def _erg(**kw):
    d = dict(x=np.zeros(1), c=45.0, zeitkosten=1350.0, einnahmen=1350.0, wartezeit_max=0.0, anteil=1.0, abweichung=0.0)
    d.update(kw)
    return M.Ergebnis(**d)


def _auswertung(**kw):
    d = dict(poa=2.2, gewinn=0.5, kosten_ohne=(20.0, 30.0), kosten_maut=(18.0, 33.0), rueckzahlung=10.0, verlierer_ohne=(False, True), verlierer_mit=(False, False),
             abstand_mit=(0.5, 0.2), einnahmen=600.0, pruefung_gg=0.0, pruefung_maut=0.0, typ_mit_gg=None, optimum=None)
    d.update(kw)
    return T.Auswertung(**d)


def test_zahlformate_dezimalkomma_minuszeichen_und_tausenderpunkt():
    assert E.zahl(2.0, 2) == "2,00" and E.zahl(-1.5, 1) == "−1,5"
    assert E.zahl(-35.0, 0) == "−35" and E.prozent(0.5, 0) == "50 %" and E.prozent(-0.294, 1) == "−29,4 %"
    assert E.vorzeichen(3.0, 0) == "+3" and E.vorzeichen(-3.0, 0) == "−3" and E.vorzeichen(0.0, 0) == "+0"
    assert E.punkt(20000) == "20.000" and E.punkt(116280) == "116.280" and E.punkt(7) == "7"


def test_verdict_vorstellung_nennt_jede_zahl_und_die_bedingungen():
    art, text = E.verdict_vorstellung(FM.vorstellung(Fr(60), Fr(1), Fr(2), Fr(1), Fr(3)))
    assert art == "success"
    for teil in ("Bei 60 Besuchern", "Kapazität 1,00", "2,00 (Warten)", "1,00 (zu früh)", "3,00 (zu spät)", "**45,0** Kosteneinheiten", "nur 22,5", "Die Schlange erreicht 22,5 Besucher",
                 "(22,5 Zeiteinheiten Wartezeit)", "Preis der Anarchie ist **2**", "gleiche Besucher", "α > β", "ohne Lernen über Tage"):
        assert teil in text, teil


def test_verdict_oeffnung_nennt_jede_zahl():
    art, text = E.verdict_oeffnung(FM.oeffnung(Fr(12), Fr(1), Fr(2), Fr(3)))
    assert art == "success"
    for teil in ("18,0 Zeiteinheiten vor der Öffnung", "Schlange von 7,2 Besuchern", "**36,0**", "beste Verteilung, im Mittel: 18,0", "Gilt für 12 Besucher", "2,00 (Warten)", "3,00 (zu spät)"):
        assert teil in text, teil


def test_verdict_maut_fein_rechnet_die_prozent_aus_den_zeitkosten():
    art, text = E.verdict_maut_fein(None, _erg(zeitkosten=1350.0, einnahmen=1349.6, wartezeit_max=0.04), 2701.2, 45.02, 45.0)
    assert art == "success"
    for teil in ("von 2701 auf 1350", "(50 % weniger)", "nimmt 1350 ein", "größte Wartezeit ist 0,0", "45,0 gegen 45,0 ohne Maut", "**vor** der Verwendung der Einnahmen"):
        assert teil in text, teil
    assert "(25 % weniger)" in E.verdict_maut_fein(None, _erg(zeitkosten=75.0), 100.0, 1.0, 1.0)[1]


def _reihe(anteile):
    return [{"breite": b, "anteil": a, "zeitkosten": 1000.0 + b, "wartezeit_max": 1.0, "einnahmen": 1.0} for b, a in zip((1, 2, 5, 10), anteile)]


def test_verdict_stufen_monoton_und_nicht_monoton():
    art, text = E.verdict_stufen(_reihe([0.9, 0.8, 0.6, 0.5]), 0.0)
    assert art == "info" and "1: 90 %, 2: 80 %, 5: 60 %, 10: 50 %" in text and "Die Reihe fällt mit der Stufenbreite." in text and "Stufen beginnen am Blockbeginn" in text
    art, text = E.verdict_stufen(_reihe([0.9, 0.8, 0.5, 0.6]), 0.5)
    assert "**nicht** monoton: bei Breite 10" in text and "halbe Stufenbreite verschoben" in text
    assert "bei Breite 2, 10" in E.verdict_stufen(_reihe([0.5, 0.8, 0.4, 0.45]), 0.0)[1]


def test_verdict_einstufig_mit_und_ohne_beste_stufe():
    e = _erg(anteil=0.4756, zeitkosten=2057.9, wartezeit_max=12.46)
    art, text = E.verdict_einstufig(e, 20.0, -35.0, 40.0, 1350.0, None)
    assert art == "info" and "Höhe 20, von −35 bis 5" in text and "**47,6 %**" in text and "Zeitkosten 2058" in text and "größte Wartezeit 12,5" in text and "Beste einstufige" not in text
    bestes = {"gleichgewichte": 360, "raster_dt": 0.25, "hoehe": 20.0, "beginn": -35.0, "breite": 40, "anteil": 0.478}
    text = E.verdict_einstufig(e, 20.0, -35.0, 40.0, 1350.0, bestes)[1]
    for teil in ("360 Gleichgewichte", "Rasterbreite 0,25", "Höhe 20, von −35 bis 5, 47,8 %", "Mindestwert für „beste“"):
        assert teil in text, teil


def test_verdict_fenster_zaehlungen_und_art():
    zeilen = [{"breite": b, "anteil": a, "zeitkosten": 100.0 * (2 - a)} for b, a in ((1, 0.96), (3, 0.875), (10, 0.5), (20, -0.294), (30, -0.997))]
    art, text = E.verdict_fenster(zeilen, 20)
    assert art == "warning" and "**−29,4 %**" in text and "bei 3 von 5 gemessenen Breiten (1, 3, 10)" in text
    assert "bei 2 Breiten (20, 30: −29 %, −100 % des möglichen Gewinns)" in text and "höher** als ohne Fenster" in text
    art, text = E.verdict_fenster(zeilen, 3)
    assert art == "info" and "**87,5 %**" in text and "Zeitkosten 112" in text
    art, text = E.verdict_fenster([{"breite": 1, "anteil": 0.4, "zeitkosten": 5.0}], 1)
    assert art == "info" and "bei keiner gemessenen Breite die Hälfte" in text and "höher" not in text
    assert E.verdict_fenster([{"breite": 1, "anteil": 0.5, "zeitkosten": 5.0}], 1)[1].count("bei 1 von 1 gemessenen Breiten (1)") == 1       # genau die Hälfte zählt mit


def test_verdict_typen_instanz_zweige():
    tp = T.Typen(0.5, (2.0, 1.0, 3.0), (2.0, 1.0, 3.0))
    art, text = E.verdict_typen_instanz(None, tp)
    assert art == "warning" and "kein Gleichgewicht gefunden" in text
    art, text = E.verdict_typen_instanz(_auswertung(), tp)
    assert art == "warning" and "Preis der Anarchie 2,20 (über 2)" in text and "vermeidet 50 %" in text and "nimmt 600 ein" in text
    assert "zahlt **Typ 2** mit Maut" in text and "Typ 2: 33,0 gegen 30,0" in text and "Rückzahlung von 10,0 je Besucher verliert kein Typ" in text
    art, text = E.verdict_typen_instanz(_auswertung(poa=1.9, verlierer_ohne=(True, True), verlierer_mit=(False, True)), tp)
    assert "(unter 2)" in text and "**Typ 1 und Typ 2**" in text and "zahlt trotzdem Typ 2 mehr" in text
    art, text = E.verdict_typen_instanz(_auswertung(poa=1.99, verlierer_ohne=(False, False)), tp)
    assert art == "info" and "(innerhalb von 0,02 um 2 (im Rasterfehler))" in text and "Kein Typ zahlt mit Maut" in text and "Schwelle 1 %" in text
    assert "(innerhalb von 0,02" not in E.verdict_typen_instanz(_auswertung(poa=2.02, verlierer_ohne=(False, False)), tp)[1]
    assert "(über 2)" in E.verdict_typen_instanz(_auswertung(poa=2.02, verlierer_ohne=(False, False)), tp)[1]


def test_verdict_typen_tabelle_nennt_alle_zaehlungen():
    z = {"instanzen": 500, "geloest": 480, "poa_ueber_2": 300, "poa_unter_2": 180, "poa_nahe_2": 25, "poa_median": 2.0645, "verlierer_ohne": 380, "verlierer_beide": 7, "verlierer_mit": 3}
    art, text = E.verdict_typen_tabelle(z)
    assert art == "info"
    for teil in ("Von 500 zufälligen", "20261207 und 20261208, je 250", "hat der Löser 480 gelöst", "über 2 in 300", "unter 2 in 180", "Median 2,06", "25 Instanzen liegen innerhalb von 0,01 um 2",
                 "in **380** Instanzen", "in 7 davon beide Typen", "in **3**", "Schwelle 1 %"):
        assert teil in text, teil


def test_verdict_endlich_zweige():
    r = {"N": 4, "alpha": 1.0, "beta": 1.0, "poa_online": 2.948, "poa_fahrplan": 1.903, "online": 6.0, "fahrplan": 9.3, "anteil_vor": 0.733}
    art, text = E.verdict_endlich(r)
    assert art == "info"
    for teil in ("Bei 4 Besuchern (α = 1,0, β = 1,0, Bedienrate 1)", "**2,95**", "(Gesamtkosten 6,0)", "**1,90**", "(Gesamtkosten 9,3)", "liegt unter 2", "73 % der Ankünfte", "nicht bewiesen"):
        assert teil in text, teil
    assert "liegt nicht unter 2" in E.verdict_endlich({**r, "poa_fahrplan": 2.0})[1]            # genau 2 ist nicht unter 2
    assert "liegt unter 2" in E.verdict_endlich({**r, "poa_fahrplan": 1.999})[1]


def test_verdict_simulation_grenze_bei_drei_standardfehlern():
    art, text = E.verdict_simulation(4.4293, 0.0143, 4.4216, 20000, 20261207)
    assert art == "info" and "20.000 Läufen (Zufalls-Seed 20261207)" in text and "4,429 ± 0,014" in text and "Rechnung 4,422" in text and "0,5 Standardfehler" in text
    assert E.verdict_simulation(1.75, 0.25, 1.0, 100, 1)[0] == "info"                           # genau 3 Standardfehler (binär exakt)
    assert E.verdict_simulation(1.76, 0.25, 1.0, 100, 1)[0] == "warning"
    assert E.verdict_simulation(0.25, 0.25, 1.0, 100, 1)[0] == "info" and E.verdict_simulation(0.24, 0.25, 1.0, 100, 1)[0] == "warning"       # Abstand nach unten


def test_verdict_atomar_zaehlungen():
    z = {"ohne": 23, "ohne_mit_gg": 3, "ohne_alle_schlangenfrei": True, "mit": 16, "mit_mit_gg": 16, "mit_alle_schlangenfrei": True, "mit_block_dabei": True, "profile_max": 116280}
    art, text = E.verdict_atomar(z)
    for teil in ("Von 23 aufgezählten", "hat in 3 ein reines Gleichgewicht (alle schlangenfrei)", "haben 16 von 16 Instanzen eines, alle schlangenfrei", "Optimalblock ist jeweils darunter", "höchstens 116.280 Profile"):
        assert teil in text, teil
    z2 = {**z, "ohne_alle_schlangenfrei": False, "mit_alle_schlangenfrei": False, "mit_block_dabei": False}
    text = E.verdict_atomar(z2)[1]
    assert "alle schlangenfrei" not in text and "Optimalblock" not in text


def test_ist_standard_nur_fuer_den_standardfall():
    assert E.ist_standard(M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)) and not E.ist_standard(M.Fall(60.0, 1.0, 2.0, 1.0, 3.25)) and not E.ist_standard(M.Fall(65.0, 1.0, 2.0, 1.0, 3.0))
    assert E.bestes_einstufig(M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)) is not None and E.bestes_einstufig(M.Fall(60.0, 1.5, 2.0, 1.0, 3.0)) is None
