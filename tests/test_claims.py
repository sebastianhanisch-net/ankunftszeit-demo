"""Jede Zahl der Befunde-Tabelle der README und die Kennzahlen stehen hier (DEMO-PLAYBOOK §4): aus denselben Auswertungsfunktionen wie in der App, nie aus einer Handrechnung im Test.

Reiter 1 ist geschlossen gerechnet (Formeln) und gegen das Raster geprüft; Reiter 2 rechnet Raster-Gleichgewichte; Reiter 3 liest die eingefrorenen Tabellen (`akz_tab_*.json`) und
rechnet die Instanz der Seitenleiste und die wenigen Besucher live. Alle Zahlen sind Modellrechnung mit erfundenen Parametern. Simulationszahlen sind Bänder (numpy-Umformungen
der Gleitkommazahlen können sich zwischen Plattformen in den letzten Stellen unterscheiden)."""

import pytest

import akz_constants as C
import akz_evaluation as E
import akz_formeln as FM
import akz_frozen as Fz
import akz_maut as M
import akz_typen as T

STANDARD = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)


def _p(x, st=1):
    return round(100 * float(x), st)


def test_k1_vorstellung_standardfall_formel_und_raster():
    v = FM.vorstellung(60, 1, 2, 1, 3)
    assert (float(v.kosten), float(v.kosten) / 2, float(v.gesamt), float(v.optimum)) == (45.0, 22.5, 2700.0, 1350.0)
    assert (float(v.t_start), float(v.t_ende), float(v.t_umschalt)) == (-45.0, 15.0, -22.5)
    assert (float(v.rate_frueh), float(v.rate_spaet), float(v.q_max), float(v.w_max)) == (2.0, 0.4, 22.5, 22.5)
    assert float(v.gesamt / v.optimum) == 2.0
    e, ras = E.raster_gleichgewicht_vorstellung(STANDARD)
    assert round(e.c, 2) == 45.02 and round(e.zeitkosten, 1) == 2701.2 and e.abweichung < 1e-9 and ras.dt == pytest.approx(0.1)
    assert round(e.zeitkosten / float(v.optimum), 3) == 2.001
    assert round(e.wartezeit_max, 2) == 22.47


def test_k2_oeffnung_standardfall_formel_und_raster():
    o = FM.oeffnung(60, 1, 2, 3)
    assert (float(o.kosten), float(o.optimum) / 60, float(o.gesamt), float(o.optimum)) == (180.0, 90.0, 10800.0, 5400.0)
    assert (float(o.t_start), float(o.rate), float(o.q_oeffnung), float(o.w_max)) == (-90.0, 0.4, 36.0, 90.0)
    _x, c, tot, _ras, ab = E.raster_gleichgewicht_oeffnung(STANDARD)
    assert round(c, 2) == 179.75 and round(tot) == 10785 and ab < 1e-9


def test_k12_anteil_vor_der_wunschzeit_nicht_alle_kommen_frueh():
    """Masse mit Ankunftszeit vor der Wunschzeit 0, aus den Formeln: Vorstellung (Einlass offen) und Öffnung (Tor zu), Standardfall."""
    v = FM.vorstellung(60, 1, 2, 1, 3)
    vor_v = v.rate_frueh * (v.t_umschalt - v.t_start) + v.rate_spaet * (0 - v.t_umschalt)
    o = FM.oeffnung(60, 1, 2, 3)
    vor_o = o.rate * (0 - o.t_start)
    assert (float(vor_v), float(vor_v / v.N)) == (54.0, 0.9) and (float(vor_o), float(vor_o / o.N)) == (36.0, 0.6)


def test_titel_ohne_alle_zur_oeffnung():
    from pathlib import Path

    import akz_texts as TX
    erste = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8").splitlines()[0]
    assert C.TITEL == TX.TITEL == "Wann kommen die Besucher? Warum so viele vor der Öffnung" and C.TITEL in erste
    assert "Warum alle zur Öffnung" not in erste + C.TITEL + TX.EINLEITUNG


def test_k3_feine_maut_halbiert_die_zeitkosten_und_jeder_zahlt_gleich_viel():
    ohne, mit, _ras, _toll = E.eingriff_fein(STANDARD)
    assert (round(ohne.zeitkosten), round(mit.zeitkosten), round(mit.einnahmen)) == (2701, 1350, 1350)
    assert round(ohne.c, 2) == 45.02 and round(mit.c, 2) == 45.00 and mit.wartezeit_max < 1e-6
    assert round(ohne.wartezeit_max, 1) == 22.5 and _p(mit.anteil) == 100.0
    assert round(mit.einnahmen / ohne.zeitkosten, 3) == 0.5


def test_k4_stufenmaut_reihe_ist_nicht_monoton_und_haengt_an_der_lage():
    lage0 = [_p(z["anteil"]) for z in E.stufen_reihe(STANDARD, 0.0)]
    lage5 = [_p(z["anteil"]) for z in E.stufen_reihe(STANDARD, 0.5)]
    assert lage0 == [90.3, 83.6, 67.0, 53.5, 43.9, 36.4, 25.6, 31.6]
    assert lage5 == [90.8, 82.6, 67.8, 50.1, 40.0, 42.0, 30.1, -2.9]
    assert lage0[-1] > lage0[-2] and lage5[5] > lage5[4] and lage5[-1] < 0           # nicht monoton; eine Stufe der Breite 60 verschlechtert bei dieser Lage
    assert [z["breite"] for z in E.stufen_reihe(STANDARD, 0.0)] == list(C.STUFEN_BREITEN)


def test_k5_einstufige_maut():
    e, _ras, _toll = E.einstufig_rechnung(STANDARD, 20.0, -35.0, 40.0)
    assert _p(e.anteil, 2) == 47.56 and round(e.zeitkosten) == 2058 and round(e.wartezeit_max, 1) == 12.5
    b = Fz.einstufig()
    assert (b["hoehe"], b["beginn"], b["breite"], b["gleichgewichte"], b["raster_dt"]) == (20.0, -35.0, 40, 360, 0.25)
    assert _p(b["anteil"]) == 47.8 and round(b["zeitkosten"], 1) == 2054.7


def test_k6_zeitfenster_tickets_breite_fenster_schlechter_als_keine():
    z = E.fenster_reihe(STANDARD)
    assert [x["breite"] for x in z] == list(C.FENSTER_BREITEN)
    assert [_p(x["anteil"]) for x in z] == [96.1, 92.1, 87.5, 77.9, 72.9, 51.9, 37.5, 16.9, -29.4, -99.7, 0.1]
    assert [round(x["zeitkosten"]) for x in z] == [1402, 1456, 1519, 1648, 1716, 1999, 2194, 2472, 3097, 4046, 2699]
    assert z[8]["zeitkosten"] > 2701.2 > z[7]["zeitkosten"] and z[9]["zeitkosten"] > 1.4 * 2701.2                # bei 20 und 30 höher als ohne Fenster
    assert round(z[-1]["wartezeit_max"], 1) == 22.5 and round(z[2]["wartezeit_max"], 1) == 3.0


def test_k7_atomares_spiel_zaehlungen():
    z = Fz.atomar_zaehlung()
    assert (z["ohne"], z["ohne_mit_gg"], z["mit"], z["mit_mit_gg"], z["profile_max"]) == (23, 3, 16, 16, 116280)
    assert z["ohne_alle_schlangenfrei"] and z["mit_alle_schlangenfrei"] and z["mit_block_dabei"]


def test_k8_zwei_typen_zaehlungen_der_500_instanzen():
    z = Fz.typen_zaehlung()
    assert (z["instanzen"], z["geloest"], z["poa_ueber_2"], z["poa_unter_2"], z["poa_nahe_2"]) == (500, 500, 349, 151, 30)
    assert (round(z["poa_mittel"], 2), round(z["poa_median"], 2), round(z["poa_min"], 2), round(z["poa_max"], 2)) == (2.08, 2.06, 1.76, 2.47)
    assert (z["verlierer_ohne"], z["verlierer_beide"], z["verlierer_genau_einer"], z["verlierer_mit"]) == (380, 0, 380, 0)
    assert round(z["abstand_min"], 3) == 0.188 and round(100 * z["gewinn_mittel"], 1) == 51.6 and z["typ_paare_nahe_schwelle"] == 43


def test_k8_die_zahl_der_verlierer_haengt_an_der_schwelle():
    ohne = {s: Fz.typen_zaehlung(None, s) for s in (0.0, 0.005, 0.01, 0.02, 0.05)}
    assert [ohne[s]["verlierer_ohne"] for s in ohne] == [434, 406, 380, 335, 230]
    assert [ohne[s]["verlierer_beide"] for s in ohne] == [8, 0, 0, 0, 0] and all(ohne[s]["verlierer_mit"] == 0 for s in ohne)
    assert E.schwellen_tabelle() == [{"schwelle": s, "ohne": ohne[s]["verlierer_ohne"], "beide": ohne[s]["verlierer_beide"], "mit": 0} for s in ohne]


def test_k9_preset_zwei_besuchertypen_ein_typ_verliert_ohne_rueckverteilung():
    a = T.loese(E.typen_von(E.Settings(**C.PRESETS["Zwei Besuchertypen"])))
    assert round(a.poa, 2) == 1.90 and _p(a.gewinn, 0) == 47.0 and round(a.einnahmen) == 717 and round(a.rueckzahlung, 1) == 12.0
    assert [round(k, 1) for k in a.kosten_ohne] == [22.1, 23.8] and [round(k, 1) for k in a.kosten_maut] == [20.8, 27.2]
    assert a.verlierer_ohne == (False, True) and a.verlierer_mit == (False, False)
    assert [round(x, 2) for x in a.abstand_mit] == [0.60, 0.36]


def test_k9_zwei_gleiche_typen_geben_preis_der_anarchie_zwei_im_rasterfehler():
    a = T.loese(E.typen_von(E.Settings()))
    assert round(a.poa, 2) == 1.99 and _p(a.gewinn, 0) == 50.0 and a.verlierer_ohne == (False, False)


def test_k10_wenige_besucher_preise_der_anarchie_nach_zwei_definitionen():
    zeilen = {z["N"]: z for z in E.endlich_tabelle(1.0, 1.0)}
    assert [round(zeilen[n]["kosten"], 2) for n in range(2, 11)] == [1.73, 3.13, 4.42, 5.66, 6.86, 8.05, 9.21, 10.37, 11.51]
    assert [round(zeilen[n]["poa_online"], 2) for n in range(2, 11)] == [3.45, 3.13, 2.95, 2.83, 2.75, 2.68, 2.63, 2.59, 2.56]
    assert [round(zeilen[n]["poa_fahrplan"], 2) for n in range(2, 11)] == [2.04, 1.95, 1.90, 1.88, 1.86, 1.85, 1.85, 1.84, 1.84]
    assert [round(100 * zeilen[n]["anteil_vor"]) for n in (2, 10)] == [83, 63]
    assert zeilen[2]["poa_fahrplan"] > 2 > zeilen[3]["poa_fahrplan"]                       # ab drei Besuchern unter 2
    assert all(z["poa_online"] > 2 for z in zeilen.values())


def test_k11_simulation_als_band():
    r = E.endlich_rechnung(4, 1.0, 1.0)
    mittel, se = E.endlich_simulation(r, C.SIM_LAEUFE, C.DEFAULT_SEED)
    assert mittel == pytest.approx(4.43, abs=0.03) and 0.010 < se < 0.020
    assert abs(mittel - r["c"]) < 3 * se
    assert round(r["c"], 4) == 4.4216
