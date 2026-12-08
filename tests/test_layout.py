"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit dem Preset). Die Tests unten stellen sicher, dass JEDER Regler der
Seitenleiste dort steht (in allen drei Ansichten) und dass jede Änderung die Markierung aufhebt. Jede Ansicht zeigt nur ihre eigenen Regler; die Werte der anderen merkt
`akz_presets.werte_sichern`."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import akz_constants as C
import akz_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")
ERSTES = next(iter(C.PRESETS))
PRESET_FUER_ANSICHT = {"rush": ERSTES, "eingriffe": "Maut gegen die Schlange", "verlierer": "Wenige Besucher"}
REGLER_JE_ANSICHT = {
    "rush": {"akz_n", "akz_s", "akz_a", "akz_b", "akz_g"},
    "eingriffe": {"akz_n", "akz_s", "akz_a", "akz_b", "akz_g", "akz_sw", "akz_lage", "akz_h1", "akz_b1", "akz_w1", "akz_tw"},
    "verlierer": {"akz_anteil", "akz_t1a", "akz_t1b", "akz_t1g", "akz_t2a", "akz_t2b", "akz_t2g", "akz_ne", "akz_ea", "akz_eb", "akz_seed"},
}


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    return None


def _schluessel(at) -> set:
    return {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}


def _anderer_wert(spec, aktuell):
    if spec.choices is not None:
        return next(w for w in spec.choices if w != aktuell)
    schritt = P.SCHRITT.get(next(k for k, s in P.SETTING_SPECS.items() if s is spec), 1)
    neu = aktuell + schritt if aktuell + schritt <= spec.hi else aktuell - schritt
    return int(neu) if spec.caster is int else neu


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert at.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [ERSTES]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    assert at.session_state["akz_ansicht"] == C.PRESETS[name]["ansicht"]


@pytest.mark.parametrize("ansicht", C.ANSICHTEN)
def test_jede_ansicht_zeigt_genau_ihre_eigenen_regler_und_alle_stehen_in_setting_specs(ansicht):
    at = _app()
    at.sidebar.button(key=f"preset_{PRESET_FUER_ANSICHT[ansicht]}").click().run()
    schluessel = _schluessel(at)
    assert schluessel == REGLER_JE_ANSICHT[ansicht] | ({"akz_seed"} if ansicht == "verlierer" else set()), schluessel ^ REGLER_JE_ANSICHT[ansicht]
    fehlt = schluessel - set(P.SETTING_SPECS)
    assert not fehlt, f"Regler {sorted(fehlt)} fehlen in SETTING_SPECS: ihre Änderung hebt das aktive Preset nicht auf"


def test_jeder_state_key_gehoert_zu_einer_ansicht():
    alle = set().union(*REGLER_JE_ANSICHT.values()) | {"akz_ansicht"}
    assert alle == set(P.SETTING_SPECS)


@pytest.mark.parametrize("state_key", sorted(set(P.SETTING_SPECS) - {"akz_ansicht"}))
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(state_key):
    ansicht = next(a for a in C.ANSICHTEN if state_key in REGLER_JE_ANSICHT[a])
    name = PRESET_FUER_ANSICHT[ansicht]
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert _typen(at)[name] == "primary"
    regler = _regler(at, state_key)
    assert regler is not None, state_key
    spec = P.SETTING_SPECS[state_key]
    regler.set_value(_anderer_wert(spec, regler.value)).run()
    assert not at.exception, [str(e) for e in at.exception]
    assert _typen(at)[name] != "primary"
    assert list(_typen(at).values()).count("primary") <= 1
    at.sidebar.button(key=f"preset_{name}").click().run()          # erneutes Anklicken markiert wieder
    assert _typen(at)[name] == "primary"


def test_aenderung_der_ansicht_hebt_die_hervorhebung_auf():
    at = _app()
    at.session_state["akz_ansicht"] = "eingriffe"
    at.run()
    assert _typen(at)[ERSTES] != "primary"


def test_werte_der_anderen_ansicht_bleiben_beim_wechsel_erhalten():
    at = _app()
    at.sidebar.slider(key="akz_a").set_value(3.0).run()
    at.session_state["akz_ansicht"] = "verlierer"
    at.run()
    at.sidebar.slider(key="akz_ne").set_value(6).run()
    at.session_state["akz_ansicht"] = "rush"
    at.run()
    assert at.sidebar.slider(key="akz_a").value == 3.0
    at.session_state["akz_ansicht"] = "verlierer"
    at.run()
    assert at.sidebar.slider(key="akz_ne").value == 6
    assert not at.exception, [str(e) for e in at.exception]


def test_adresse_spiegelt_die_konfiguration():
    at = _app()
    at.sidebar.slider(key="akz_a").set_value(3.5).run()
    assert at.query_params["a"] == ["3.5"] or at.query_params["a"] == "3.5"
    assert "ansicht" in at.query_params
