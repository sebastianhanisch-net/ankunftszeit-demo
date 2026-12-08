"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Hilfetexte gegen die Rechnung; Permalink-Grenzen und Raster der Regler."""

import pytest

import akz_constants as C
import akz_evaluation as E
import akz_frozen as Fz
import akz_maut as M
import akz_presets as P
import akz_typen as T


def _settings(name) -> E.Settings:
    return E.Settings(**C.PRESETS[name])


def test_jedes_preset_hat_hilfetext_und_nur_bekannte_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert "ansicht" in preset and preset["ansicht"] in C.ANSICHTEN, name
        assert C.PRESET_HELP[name]


def test_preset_werte_liegen_in_den_reglergrenzen_und_auswahlen():
    for name in C.PRESETS:
        for state_key, wert in P.preset_werte(name).items():
            spec = P.SETTING_SPECS[state_key]
            if spec.choices is not None:
                assert wert in spec.choices, (name, state_key)
            else:
                assert spec.lo <= wert <= spec.hi, (name, state_key)
                assert P.auf_raster(state_key, wert) == pytest.approx(wert), (name, state_key)


def test_standard_preset_ist_die_standardeinstellung():
    erstes = next(iter(C.PRESETS))
    assert erstes.endswith("(Voreinstellung)")
    assert P.preset_werte(erstes) == {k: s.default for k, s in P.SETTING_SPECS.items()}
    assert _settings(erstes) == E.Settings()


def test_setting_specs_decken_jeden_preset_schluessel_ab_und_beginnen_mit_akz():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    assert all(k.startswith("akz_") for k in P.SETTING_SPECS) and "akz_select" not in P.SETTING_SPECS


def test_presets_unterscheiden_sich_paarweise():
    werte = [tuple(sorted(P.preset_werte(n).items())) for n in C.PRESETS]
    assert len(set(werte)) == len(werte)


def test_hilfetexte_der_presets_stimmen_mit_der_rechnung():
    standard = E.vorstellung(E.Settings())
    assert (float(standard.N), float(standard.s), float(standard.alpha), float(standard.beta), float(standard.gamma)) == (60.0, 1.0, 2.0, 1.0, 3.0)
    assert "60 Besucher, Kapazität 1 je Zeiteinheit, Kostensätze 2 (Warten), 1 (zu früh), 3 (zu spät)" in C.PRESET_HELP["Weihnachtsmarkt-Öffnung (Voreinstellung)"]
    # „Warten kaum teurer“: längere Schlange, Kosten je Besucher hängen nicht von α ab
    kaum = E.vorstellung(_settings("Warten kaum teurer als Frühkommen"))
    assert (float(kaum.alpha), float(kaum.beta)) == (1.5, 1.25) and float(kaum.q_max) > float(standard.q_max)
    assert float(kaum.kosten) == pytest.approx(float(E.vorstellung(E.Settings(a=3.0, b=1.25)).kosten))
    # Maut gegen die Schlange: Stufenbreite 10
    assert _settings("Maut gegen die Schlange").sw == 10 and "Stufen von 10 Zeiteinheiten Breite" in C.PRESET_HELP["Maut gegen die Schlange"]
    # Tickets: schmal bessere Zeitkosten als freie Ankunft, breit schlechter
    fall = E.fall(E.Settings())
    reihe = {z["breite"]: z["anteil"] for z in E.fenster_reihe(fall)}
    assert _settings("Zeitfenster-Tickets, schmale Fenster").tw == 3 and reihe[3] > 0.8
    assert _settings("Zeitfenster-Tickets, breite Fenster").tw == 20 and reihe[20] < 0
    # zwei Typen: ein Typ zahlt mit Maut mehr als ohne
    a = T.loese(E.typen_von(_settings("Zwei Besuchertypen")))
    assert a is not None and a.verlierer_ohne.count(True) == 1 and not any(a.verlierer_mit)
    # wenige Besucher: vier Besucher
    assert _settings("Wenige Besucher").ne == 4 and "Vier Besucher" in C.PRESET_HELP["Wenige Besucher"]
    assert Fz.typen_zaehlung()["geloest"] == 500


def test_permalink_grenzen_und_auswahl():
    spec = P.SETTING_SPECS["akz_a"]
    assert P.aus_adresse(spec, "99") == C.A_MAX and P.aus_adresse(spec, "-3") == C.A_MIN
    assert P.aus_adresse(spec, "nan") is None and P.aus_adresse(spec, "abc") is None and P.aus_adresse(spec, "") is None
    assert P.aus_adresse(P.SETTING_SPECS["akz_ansicht"], "verlierer") == "verlierer" and P.aus_adresse(P.SETTING_SPECS["akz_ansicht"], "x") is None
    assert P.aus_adresse(P.SETTING_SPECS["akz_sw"], "10") == 10 and P.aus_adresse(P.SETTING_SPECS["akz_sw"], "7") is None
    assert P.aus_adresse(P.SETTING_SPECS["akz_lage"], "0.5") == 0.5 and P.aus_adresse(P.SETTING_SPECS["akz_lage"], "0.3") is None
    assert P.aus_adresse(P.SETTING_SPECS["akz_tw"], "20") == 20 and P.aus_adresse(P.SETTING_SPECS["akz_tw"], "4") is None
    assert P.aus_adresse(P.SETTING_SPECS["akz_n"], "500") == C.N_MAX and P.aus_adresse(P.SETTING_SPECS["akz_n"], "61.6") == 61
    assert P.aus_adresse(P.SETTING_SPECS["akz_seed"], "-5") == 0


def test_raster_der_regler():
    assert P.auf_raster("akz_a", 2.0000001) == 2.0 and P.auf_raster("akz_a", 2.04) == 2.0 and P.auf_raster("akz_a", 2.06) == 2.1
    assert P.auf_raster("akz_n", 63) == 65 and isinstance(P.auf_raster("akz_n", 63), int)
    assert P.auf_raster("akz_s", 1.1) == 1.0 and P.auf_raster("akz_s", 1.2) == 1.25
    assert P.auf_raster("akz_ne", 7) == 7 and P.auf_raster("akz_seed", 7) == 7
    assert P.auf_raster("akz_b1", -33) == -35.0
    assert P.auf_raster("akz_t1g", 1.64) == 1.6


def test_alle_regler_mit_schritt_liegen_mit_ihrem_standard_auf_dem_raster():
    for key, schritt in P.SCHRITT.items():
        spec = P.SETTING_SPECS[key]
        assert spec.lo <= spec.default <= spec.hi and P.auf_raster(key, spec.default) == pytest.approx(spec.default), key
        assert (spec.hi - spec.lo) / schritt == pytest.approx(round((spec.hi - spec.lo) / schritt)), key      # das Maximum liegt auf dem Raster
    assert C.B_MAX < C.A_MIN                                                                                  # α > β bleibt für alle Reglerwerte erfüllt
    assert C.TB_MAX < 1.0
    _ = M
