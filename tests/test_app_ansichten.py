"""Alle drei Ansichten der App im AppTest (die Vorlage `test_app.py` prüft nur die Voreinstellung): jeder Regler jeder Ansicht an seinen Grenzen, dazu die Inhalte:
Kennzahlen der Voreinstellung, Verdikte unter den Kernfragen, die Tabs mit eigenem Button (Simulation) und die Ansicht „Wer verliert?“ mit den Zählungen der Tabelle."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import akz_constants as C
import akz_frozen as Fz

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
REGLER_ARTEN = ("slider", "select_slider", "radio", "number_input")


def _app(ansicht="rush") -> AppTest:
    at = AppTest.from_file(APP_PATH)
    if ansicht != "rush":
        at.session_state["akz_ansicht"] = ansicht
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _texte(at):
    return [e.value for e in list(at.info) + list(at.warning) + list(at.success) + list(at.error)]


def _metrik(at):
    return {m.label: m.value for m in at.metric}


@pytest.mark.parametrize("ansicht", C.ANSICHTEN)
def test_jeder_regler_der_ansicht_an_min_und_max_laeuft(ansicht):
    ref = _app(ansicht)
    regler = [(art, w.key) for art in REGLER_ARTEN for w in getattr(ref.sidebar, art)]
    assert regler
    for art, key in regler:
        werte = {"slider": lambda w: (w.min, w.max), "number_input": lambda w: (w.min, w.max),
                 "select_slider": lambda w: (w.options[0], w.options[-1]), "radio": lambda w: (C.STUFEN_LAGEN[0], C.STUFEN_LAGEN[-1])}[art](getattr(ref.sidebar, art)(key=key))
        for wert in werte:
            at = _app(ansicht)
            w = getattr(at.sidebar, art)(key=key)
            if art == "select_slider":
                opts = list(w.options)
                wert = opts[0] if wert == werte[0] else opts[-1]
                w.set_value(type(w.value)(wert)).run(timeout=TIMEOUT)
            else:
                w.set_value(int(wert) if isinstance(w.value, int) else wert).run(timeout=TIMEOUT)
            assert not at.exception, (ansicht, key, wert, [str(e) for e in at.exception])


def test_rush_voreinstellung_zeigt_die_zahlen_des_standardfalls():
    at = _app()
    m = _metrik(at)
    assert m["Kosten je Besucher"] == "45,0" and m["Beste Verteilung ohne Schlange"] == "22,5" and m["Größte Schlange"] == "22,5" and m["Längste Wartezeit"] == "22,5"
    assert m["Früheste Ankunft vor der Öffnung"] == "90,0" and m["Schlange bei Öffnung"] == "36,0" and m["Kosten je Besucher (Öffnung)"] == "180,0"
    texte = " ".join(_texte(at))
    assert "**45,0** Kosteneinheiten" in texte and "Preis der Anarchie ist **2**" in texte and "90,0 Zeiteinheiten vor der Öffnung" in texte and "**180,0**" in texte
    assert [e.label for e in at.expander] == ["💬 In einfachen Worten", "🔧 Wie wir das erreichen – vollständiger Methodenvergleich", "⚠️ Annahmen, Grenzen und bekannte Probleme", "📐 Mathematische Formulierung"]


def test_rush_regler_wirken_auf_die_kennzahlen():
    at = _app()
    at.sidebar.slider(key="akz_n").set_value(120).run()
    assert _metrik(at)["Kosten je Besucher"] == "90,0"                 # δN/s mit N = 120
    at.sidebar.slider(key="akz_s").set_value(2.0).run()
    assert _metrik(at)["Kosten je Besucher"] == "45,0"                 # N/s = 60
    assert not at.exception, [str(e) for e in at.exception]


def test_rush_raster_tab_zeigt_formel_und_raster_nebeneinander():
    at = _app()
    zeilen = at.dataframe[0].value
    assert list(zeilen["Fall"]) == ["Vorstellung", "Öffnung"]
    assert float(zeilen["Kosten je Besucher, Raster"][0].replace(",", ".")) == pytest.approx(45.02, abs=0.01)
    assert float(zeilen["Kosten je Besucher, Formel"][1].replace(",", ".")) == pytest.approx(180.0)


def test_eingriffe_voreinstellung_zeigt_maut_stufen_einstufig_und_fenster():
    at = _app("eingriffe")
    m = _metrik(at)
    assert m["Zeitkosten ohne Maut"] == "2701" and m["Zeitkosten mit feiner Maut"] == "1350" and m["Einnahmen der feinen Maut"] == "1350"
    texte = " ".join(_texte(at))
    assert "von 2701 auf 1350 (50 % weniger)" in texte and "nimmt 1350 ein" in texte
    assert "1: 90 %, 2: 84 %, 5: 67 %, 10: 53 %, 15: 44 %, 20: 36 %, 30: 26 %, 60: 32 %" in texte and "**nicht** monoton: bei Breite 60" in texte
    assert "Die eine Stufe (Höhe 20, von −35 bis 5) schafft **47,6 %**" in texte and "47,8 %" in texte and "360 Gleichgewichte" in texte
    assert "Bei Fenstern von 10 Zeiteinheiten Breite: Anteil am möglichen Gewinn **51,9 %**" in texte and "höher** als ohne Fenster bei 2 Breiten (20, 30" in texte


def test_eingriffe_breite_fenster_gibt_eine_warnung_und_andere_lage_andere_zahlen():
    at = _app("eingriffe")
    at.sidebar.select_slider(key="akz_tw").set_value(20).run()
    assert any("**−29,4 %**" in w.value for w in at.warning)
    at.sidebar.radio(key="akz_lage").set_value(0.5).run()
    texte = " ".join(_texte(at))
    assert "1: 91 %, 2: 83 %, 5: 68 %, 10: 50 %, 15: 40 %, 20: 42 %, 30: 30 %, 60: −3 %" in texte and "halbe Stufenbreite verschoben" in texte
    assert not at.exception, [str(e) for e in at.exception]


def test_eingriffe_ausserhalb_des_standardfalls_fehlt_die_tabelle_der_besten_stufe():
    at = _app("eingriffe")
    at.sidebar.slider(key="akz_g").set_value(3.5).run()
    assert "Beste einstufige" not in " ".join(_texte(at)) and not at.exception


def test_verlierer_voreinstellung_zeigt_zaehlungen_der_tabelle_und_wenige_besucher():
    at = _app("verlierer")
    z = Fz.typen_zaehlung()
    texte = " ".join(_texte(at))
    assert f"hat der Löser {z['geloest']} gelöst" in texte and f"über 2 in {z['poa_ueber_2']}" in texte and f"in **{z['verlierer_ohne']}** Instanzen" in texte
    assert "Bei 4 Besuchern (α = 1,0, β = 1,0, Bedienrate 1) ist der Preis der Anarchie **2,95**" in texte and "**1,90** gegen den besten festen Fahrplan" in texte
    assert "Kein Typ zahlt mit Maut" in texte                          # zwei gleiche Typen
    m = _metrik(at)
    assert m["Preis der Anarchie (zwei Typen)"] == "1,99" and m["Preis der Anarchie, N = 4 (Online)"] == "2,95"
    assert len(at.dataframe) >= 2


def test_preset_zwei_besuchertypen_zeigt_den_verlierer():
    at = _app()
    at.sidebar.button(key="preset_Zwei Besuchertypen").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    warnung = " ".join(w.value for w in at.warning)
    assert "zahlt **Typ 2** mit Maut (Zeit plus Maut) mehr als ohne" in warnung and "Typ 2: 27,2 gegen 23,8" in warnung and "verliert kein Typ" in warnung


def test_simulation_hat_eigenen_button_und_zeigt_zufalls_seed():
    at = _app("verlierer")
    assert not [i for i in _texte(at) if i.startswith("Simulation mit")]
    at.button(key="sim_start").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    text = [i for i in _texte(at) if i.startswith("Simulation mit")]
    assert text and "20.000 Läufen (Zufalls-Seed 20261207)" in text[0] and "Rechnung 4,422" in text[0]
    at.sidebar.button[-1].click().run(timeout=TIMEOUT)               # neuer Zufalls-Seed: der Button der Simulation gilt nur für den alten
    assert at.sidebar.number_input(key="akz_seed").value != 20261207
    assert not [i for i in _texte(at) if i.startswith("Simulation mit")]


def test_atomares_spiel_tab_zeigt_die_zaehlung():
    at = _app("verlierer")
    texte = " ".join(_texte(at))
    assert "Von 23 aufgezählten Instanzen ohne Maut (N = 3 bis 7) hat in 3 ein reines Gleichgewicht" in texte and "haben 16 von 16 Instanzen eines" in texte
