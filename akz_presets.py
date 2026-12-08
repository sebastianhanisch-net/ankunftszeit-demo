"""Einstellungen, Permalink, Presets und Zufalls-Seed-Button.

Jede Ansicht (Reiter) zeigt nur ihre eigenen Regler. Streamlit verwirft den Zustand eines nicht gezeichneten Reglers; deshalb stehen alle Werte
zusätzlich unter KEPT und werden vor jedem Lauf von dort zurückgeholt (`werte_sichern`). Gleitkommaregler laufen auf ihr Raster (zwei Dezimalstellen).
Alle Widget-Schlüssel beginnen mit `akz_` (der Schlüssel `akz_select` anderer Demos wird nicht benutzt)."""

import random
from dataclasses import dataclass

import streamlit as st

import akz_constants as C

KEPT = "akz_werte"


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    choices: tuple | None = None


SETTING_SPECS = {
    "akz_ansicht": SettingSpec("ansicht", str, C.ANSICHTEN[0], choices=C.ANSICHTEN),
    "akz_n": SettingSpec("n", int, C.DEFAULT_N, C.N_MIN, C.N_MAX),
    "akz_s": SettingSpec("s", float, C.DEFAULT_S, C.S_MIN, C.S_MAX),
    "akz_a": SettingSpec("a", float, C.DEFAULT_A, C.A_MIN, C.A_MAX),
    "akz_b": SettingSpec("b", float, C.DEFAULT_B, C.B_MIN, C.B_MAX),
    "akz_g": SettingSpec("g", float, C.DEFAULT_G, C.G_MIN, C.G_MAX),
    "akz_sw": SettingSpec("sw", int, C.DEFAULT_STUFE, choices=C.STUFEN_BREITEN),
    "akz_lage": SettingSpec("lage", float, C.DEFAULT_LAGE, choices=C.STUFEN_LAGEN),
    "akz_h1": SettingSpec("h1", float, C.DEFAULT_H1, C.H1_MIN, C.H1_MAX),
    "akz_b1": SettingSpec("b1", float, C.DEFAULT_B1, C.B1_MIN, C.B1_MAX),
    "akz_w1": SettingSpec("w1", float, C.DEFAULT_W1, C.W1_MIN, C.W1_MAX),
    "akz_tw": SettingSpec("tw", int, C.DEFAULT_FENSTER, choices=C.FENSTER_BREITEN),
    "akz_anteil": SettingSpec("anteil", float, C.DEFAULT_ANTEIL, C.ANTEIL_MIN, C.ANTEIL_MAX),
    "akz_t1a": SettingSpec("t1a", float, C.DEFAULT_T1[0], C.TA_MIN, C.TA_MAX),
    "akz_t1b": SettingSpec("t1b", float, C.DEFAULT_T1[1], C.TB_MIN, C.TB_MAX),
    "akz_t1g": SettingSpec("t1g", float, C.DEFAULT_T1[2], C.TG_MIN, C.TG_MAX),
    "akz_t2a": SettingSpec("t2a", float, C.DEFAULT_T2[0], C.TA_MIN, C.TA_MAX),
    "akz_t2b": SettingSpec("t2b", float, C.DEFAULT_T2[1], C.TB_MIN, C.TB_MAX),
    "akz_t2g": SettingSpec("t2g", float, C.DEFAULT_T2[2], C.TG_MIN, C.TG_MAX),
    "akz_ne": SettingSpec("ne", int, C.DEFAULT_NE, C.NE_MIN, C.NE_MAX),
    "akz_ea": SettingSpec("ea", float, C.DEFAULT_EA, C.EA_MIN, C.EA_MAX),
    "akz_eb": SettingSpec("eb", float, C.DEFAULT_EB, C.EB_MIN, C.EB_MAX),
    "akz_seed": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
}
PRESET_KEYS = {k.url_param: key for key, k in SETTING_SPECS.items()}
SCHRITT = {"akz_n": C.N_SCHRITT, "akz_s": C.S_SCHRITT, "akz_a": C.A_SCHRITT, "akz_b": C.B_SCHRITT, "akz_g": C.G_SCHRITT, "akz_h1": C.H1_SCHRITT,
           "akz_b1": C.B1_SCHRITT, "akz_w1": C.W1_SCHRITT, "akz_anteil": C.ANTEIL_SCHRITT, "akz_t1a": C.TA_SCHRITT, "akz_t1b": C.TB_SCHRITT,
           "akz_t1g": C.TG_SCHRITT, "akz_t2a": C.TA_SCHRITT, "akz_t2b": C.TB_SCHRITT, "akz_t2g": C.TG_SCHRITT, "akz_ea": C.EA_SCHRITT, "akz_eb": C.EB_SCHRITT}


def auf_raster(state_key: str, wert):
    """Wert eines Reglers auf sein Raster (zwei Dezimalstellen; ganzzahlige Regler als int); Auswahlen und andere Regler unverändert."""
    if state_key in SCHRITT:
        spec = SETTING_SPECS[state_key]
        schritt = SCHRITT[state_key]
        r = round(round((float(wert) - spec.lo) / schritt) * schritt + spec.lo, 2)
        return int(round(r)) if spec.caster is int else r
    return wert


def preset_werte(name) -> dict:
    """Vollständige Einstellungen eines Presets: {state_key: Wert}; fehlende Angaben sind die Standardwerte."""
    angaben = {PRESET_KEYS[k]: v for k, v in C.PRESETS[name].items()}
    return {state_key: angaben.get(state_key, spec.default) for state_key, spec in SETTING_SPECS.items()}


def werte_sichern():
    """Vor dem Zeichnen: Werte gezeichneter Regler merken, Werte verworfener Regler zurückholen."""
    gemerkt = st.session_state.setdefault(KEPT, {})
    for key, spec in SETTING_SPECS.items():
        wert = st.session_state.get(key)
        if wert is not None:
            gemerkt[key] = wert
        st.session_state[key] = gemerkt.get(key, spec.default)


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def aus_adresse(spec: SettingSpec, text: str):
    """Wert eines Adressparameters, auf Grenzen bzw. Auswahl beschränkt; None, wenn er unbrauchbar ist."""
    try:
        wert = spec.caster(text) if spec.caster is not int else int(float(text))
    except (ValueError, TypeError, OverflowError):
        return None
    if spec.choices is not None:
        return next((c for c in spec.choices if c == wert), None)
    if wert != wert:                                            # "nan"
        return None
    if spec.lo is not None:
        wert = max(spec.lo, wert)
    if spec.hi is not None:
        wert = min(spec.hi, wert)
    return spec.caster(wert)


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen (auf Grenzen und Raster gebracht)."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            wert = aus_adresse(spec, qp[spec.url_param])
            if wert is not None:
                st.session_state[state_key] = auf_raster(state_key, wert)
    st.session_state["permalink_loaded"] = True


def sync_query_params():
    """Die Adresszeile spiegelt die Konfiguration (nur Werte, die vom Standard abweichen, dazu die Ansicht)."""
    try:
        neu = {}
        for state_key, spec in SETTING_SPECS.items():
            wert = st.session_state[state_key]
            if not _gleich(wert, spec.default) or state_key == "akz_ansicht":
                neu[spec.url_param] = str(wert)
        if dict(st.query_params) != neu:
            st.query_params.from_dict(neu)
    except Exception:
        pass


def _gleich(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        try:
            return abs(float(a) - float(b)) < 1e-9
        except (TypeError, ValueError):
            return False
    return a == b


def apply_preset(name):
    gemerkt = st.session_state.setdefault(KEPT, {})
    for state_key, wert in preset_werte(name).items():
        st.session_state[state_key] = gemerkt[state_key] = wert


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (jeder Eintrag in SETTING_SPECS zählt)."""
    for name in C.PRESETS:
        soll = preset_werte(name)
        if all(_gleich(st.session_state.get(state_key, spec.default), soll[state_key]) for state_key, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    gemerkt = st.session_state.setdefault(KEPT, {})
    st.session_state["akz_seed"] = gemerkt["akz_seed"] = random.randint(0, C.SEED_MAX)


def settings_aus_zustand():
    """Aktuelle Einstellungen als `akz_evaluation.Settings`."""
    import akz_evaluation as E

    z = st.session_state
    return E.Settings(ansicht=z["akz_ansicht"], n=int(z["akz_n"]), s=float(z["akz_s"]), a=float(z["akz_a"]), b=float(z["akz_b"]), g=float(z["akz_g"]),
                      sw=int(z["akz_sw"]), lage=float(z["akz_lage"]), h1=float(z["akz_h1"]), b1=float(z["akz_b1"]), w1=float(z["akz_w1"]), tw=int(z["akz_tw"]),
                      anteil=float(z["akz_anteil"]), t1a=float(z["akz_t1a"]), t1b=float(z["akz_t1b"]), t1g=float(z["akz_t1g"]),
                      t2a=float(z["akz_t2a"]), t2b=float(z["akz_t2b"]), t2g=float(z["akz_t2g"]), ne=int(z["akz_ne"]), ea=float(z["akz_ea"]), eb=float(z["akz_eb"]),
                      seed=int(z["akz_seed"]))
