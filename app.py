"""Wann kommen die Besucher? Warum so viele vor der Öffnung -interaktive Fall-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein erfundener Weihnachtsmarkt mit einem Einlass: Jeder Besucher wählt seine Ankunftszeit, früh kommen und Warten kosten. Reiter 1: die Spitze zur Öffnung und ihre Kosten (Formeln und
Raster-Gleichgewicht). Reiter 2: Maut (fein, in Stufen, eine Stufe) und Zeitfenster-Tickets. Reiter 3: die Gegenfälle, zwei verschiedene Besuchertypen und wenige Besucher.
Aufbau und Regeln stehen im DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import akz_constants as C
import akz_evaluation as E
import akz_frozen as Fz
import akz_maut as M
import akz_texts as T
import akz_typen as TY
import akz_visualization as V
from akz_layout import dunkles_design, kopf_css
from akz_presets import bounds, load_permalink_settings, randomize_seed, settings_aus_zustand, sidebar_presets, sync_query_params, werte_sichern

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title=f"{T.TITEL} – Sebastian Hanisch", layout="wide")


def _fall(k):
    return M.Fall(float(k[0]), float(k[1]), float(k[2]), float(k[3]), float(k[4]))


@st.cache_data(show_spinner=False, max_entries=32)
def _raster_vorstellung(k):
    f = _fall(k)
    return E.raster_gleichgewicht_vorstellung(f)


@st.cache_data(show_spinner=False, max_entries=32)
def _raster_oeffnung(k):
    return E.raster_gleichgewicht_oeffnung(_fall(k))


@st.cache_data(show_spinner=False, max_entries=16)
def _fein(k):
    return E.eingriff_fein(_fall(k))


@st.cache_data(show_spinner=False, max_entries=16)
def _stufen_reihe(k, lage):
    return E.stufen_reihe(_fall(k), lage)


@st.cache_data(show_spinner=False, max_entries=16)
def _stufen_einzeln(k, breite, lage):
    return E.stufen_einzeln(_fall(k), breite, lage)


@st.cache_data(show_spinner=False, max_entries=32)
def _einstufig(k, hoehe, beginn, breite):
    return E.einstufig_rechnung(_fall(k), hoehe, beginn, breite)


@st.cache_data(show_spinner=False, max_entries=16)
def _fenster_reihe(k):
    return E.fenster_reihe(_fall(k))


@st.cache_data(show_spinner=False, max_entries=32)
def _fenster_einzeln(k, breite):
    return E.fenster_einzeln(_fall(k), breite)


@st.cache_data(show_spinner=False, max_entries=16)
def _typen_instanz(werte):
    anteil, t1, t2 = werte
    return TY.loese(TY.Typen(anteil, tuple(t1), tuple(t2)))


@st.cache_data(show_spinner=False, max_entries=16)
def _endlich(n, a, b):
    return E.endlich_rechnung(n, a, b)


@st.cache_data(show_spinner=False, max_entries=8)
def _endlich_tabelle(a, b):
    return E.endlich_tabelle(a, b)


@st.cache_data(show_spinner=False, max_entries=8)
def _simulation(n, a, b, seed):
    return E.endlich_simulation(_endlich(n, a, b), C.SIM_LAEUFE, seed)


@st.cache_data(show_spinner=False)
def _schwellen():
    return E.schwellen_tabelle()


def _melde(art_text):
    getattr(st, art_text[0])(art_text[1])


def _auswahl_name(x):
    return C.ANSICHT_NAMEN[x]


def _breite_name(w):
    return f"{w}"


def _lage_name(x):
    return C.LAGE_NAMEN[x]


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in akz_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title(f"🎄 {T.TITEL}")
st.markdown(T.EINLEITUNG)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/ankunftszeit-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein erfundener Weihnachtsmarkt hat einen Einlass, an dem ein Besucher nach dem anderen abgefertigt wird. Jeder Besucher wählt selbst, wann er kommt: Früh kommen kostet, spät kommen kostet, und Warten in der Schlange kostet mehr als frühes Kommen. Im Modell kommen die meisten früh, obwohl die Kapazität für alle reicht, und die Schlange kostet jeden mehr, als nötig wäre. Die Demo zeigt, was eine Maut oder Zeitfenster-Tickets daran ändern, und rechnet die Gegenfälle: Fenster von 20 und 30 Zeiteinheiten Breite sind in den gerechneten Fällen schlechter als keine, bei verschiedenen Besuchern kann ein Typ mit Maut draufzahlen, und bei wenigen Besuchern hängt der Befund davon ab, womit man vergleicht. Alle Zahlen sind erfunden; es ist ein Anwendungsbeispiel, keine Beratung.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/ankunftszeit-erklaert.html)
        """
    )
# erklaerseite:einfach:end
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
werte_sichern()      # Werte gezeichneter Regler merken, Werte nicht gezeichneter zurückholen (jede Ansicht zeigt nur ihre eigenen Regler)

st.markdown("## 🔬 Ansicht")
ansicht = st.segmented_control("Ansicht", C.ANSICHTEN, key="akz_ansicht", format_func=_auswahl_name, label_visibility="collapsed") or C.ANSICHTEN[0]


def _fall_regler():
    st.markdown("**Der Einlass (Modell)**")
    st.slider("Besucherzahl N", *bounds("akz_n"), step=C.N_SCHRITT, key="akz_n", help="Masse der Besucher, alle gleich. Die Kapazität unten reicht für alle: der Einlass ist nach N/s Zeiteinheiten leer.")
    st.slider("Kapazität s (Besucher je Zeiteinheit)", *bounds("akz_s"), step=C.S_SCHRITT, key="akz_s", format="%.2f")
    st.slider("Kostensatz Warten α", *bounds("akz_a"), step=C.A_SCHRITT, key="akz_a", format="%.1f", help="Kosten je Zeiteinheit in der Schlange. Die Rechnung verlangt α > β; der Regler beginnt über dem größten β.")
    st.slider("Kostensatz zu früh β", *bounds("akz_b"), step=C.B_SCHRITT, key="akz_b", format="%.2f", help="Kosten je Zeiteinheit, die man vor der Wunschzeit abgefertigt wird (nur Vorstellung, nicht Öffnung).")
    st.slider("Kostensatz zu spät γ", *bounds("akz_g"), step=C.G_SCHRITT, key="akz_g", format="%.2f", help="Kosten je Zeiteinheit, die man nach der Wunschzeit abgefertigt wird.")


with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    if ansicht == "rush":
        _fall_regler()
    elif ansicht == "eingriffe":
        _fall_regler()
        st.markdown("**Maut in Stufen (E3)**")
        st.select_slider("Stufenbreite (Zeiteinheiten)", C.STUFEN_BREITEN, key="akz_sw", help="Breite der Stufen der gemittelten Maut; die Stufen sind nicht optimiert.")
        st.radio("Lage der Stufen", C.STUFEN_LAGEN, key="akz_lage", format_func=_lage_name, help="Wo die Stufengrenzen gegen den Beginn des Blocks liegen: die Lage ändert den Anteil.")
        st.markdown("**Eine einzige Stufe (E3)**")
        st.slider("Höhe (Kosteneinheiten)", *bounds("akz_h1"), step=C.H1_SCHRITT, key="akz_h1", format="%.0f")
        st.slider("Beginn (Zeiteinheiten zur Wunschzeit)", *bounds("akz_b1"), step=C.B1_SCHRITT, key="akz_b1", format="%.0f")
        st.slider("Breite (Zeiteinheiten)", *bounds("akz_w1"), step=C.W1_SCHRITT, key="akz_w1", format="%.0f")
        st.markdown("**Zeitfenster-Tickets (E4)**")
        st.select_slider("Fensterbreite (Zeiteinheiten)", C.FENSTER_BREITEN, key="akz_tw", help="Fenster der Kapazität s·Breite, ab Beginn des Blocks; ein Fenster so breit wie der Block ist freie Ankunft.")
    else:
        st.markdown("**Zwei Besuchertypen (E5)**")
        st.slider("Anteil Typ 1", *bounds("akz_anteil"), step=C.ANTEIL_SCHRITT, key="akz_anteil", format="%.2f", help="Anteil der Besucher vom Typ 1 an 60 Besuchern (Kapazität 1).")
        for i in (1, 2):
            st.markdown(f"*Typ {i}*")
            st.slider(f"α (Warten), Typ {i}", *bounds(f"akz_t{i}a"), step=C.TA_SCHRITT, key=f"akz_t{i}a", format="%.1f")
            st.slider(f"β/α (zu früh), Typ {i}", *bounds(f"akz_t{i}b"), step=C.TB_SCHRITT, key=f"akz_t{i}b", format="%.2f", help="β als Anteil von α; unter 1, also α > β.")
            st.slider(f"γ/α (zu spät), Typ {i}", *bounds(f"akz_t{i}g"), step=C.TG_SCHRITT, key=f"akz_t{i}g", format="%.1f", help="γ als Anteil von α.")
        st.markdown("**Wenige Besucher (E6)**")
        st.slider("Besucherzahl N", *bounds("akz_ne"), key="akz_ne")
        st.slider("Kostensatz Warten α", *bounds("akz_ea"), step=C.EA_SCHRITT, key="akz_ea", format="%.1f", help="Bedienrate 1; Kosten α·Wartezeit + β·Bedienbeginn.")
        st.slider("Kostensatz früh β (Bedienbeginn)", *bounds("akz_eb"), step=C.EB_SCHRITT, key="akz_eb", format="%.1f")
        st.number_input("Zufalls-Seed (Simulation)", *bounds("akz_seed"), key="akz_seed", step=1)
        st.button("🎲 Neuen Zufalls-Seed würfeln", width="stretch", on_click=randomize_seed)

sync_query_params()
S = settings_aus_zustand()
K = (S.n, S.s, S.a, S.b, S.g)
F = _fall(K)

# =====================================================================================================================================================
# Reiter 1: Viele kommen vor der Öffnung
# =====================================================================================================================================================

if ansicht == "rush":
    v = E.vorstellung(S)
    o = E.oeffnung(S)
    st.markdown("## 🎯 Ergebnis")
    st.caption("Geschlossene Formeln, gegengeprüft auf einem Zeitraster (Expander unten). Alle Zahlen sind Modellannahmen.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Kosten je Besucher", E.zahl(float(v.kosten), 1), help="Zeit plus Wartekosten im Gleichgewicht (Einlass offen).")
    m2.metric("Beste Verteilung ohne Schlange", E.zahl(float(v.kosten) / 2, 1), help="Kosten je Besucher im Mittel, wenn alle in einem Block ohne Schlange abgefertigt werden (der Einzelne zahlt je nach Platz im Block weniger oder mehr).")
    m3.metric("Größte Schlange", E.zahl(float(v.q_max), 1), help="Besucher in der Schlange zur Umschaltzeit.")
    m4.metric("Längste Wartezeit", E.zahl(float(v.w_max), 1), help="Zeiteinheiten.")
    st.plotly_chart(V.vorstellung(v), width="stretch", key="main_chart")
    st.caption("Oben die Ankunftsrate im Gleichgewicht, die gestrichelte Linie ist die Kapazität; unten die Schlange. Die Wunschzeit liegt bei 0.")

    st.markdown("## ❓ Kernfragen")
    st.markdown(T.KERNFRAGEN_RUSH)
    st.markdown("---")

    st.markdown("### E1: Warum kommen so viele früh? (Vorstellung, Einlass offen)")
    _melde(E.verdict_vorstellung(v))
    st.caption("Gegenfall α ≤ β (Warten ist nicht teurer als zu frühes Kommen): außerhalb des Modells und nicht untersucht; die Regler lassen ihn nicht zu (α ≥ 1,5, β ≤ 1,25).")

    st.markdown("### E2: Die Öffnungsspitze (Tor geschlossen bis zur Wunschzeit)")
    m1, m2, m3 = st.columns(3)
    m1.metric("Früheste Ankunft vor der Öffnung", E.zahl(-float(o.t_start), 1), help="Zeiteinheiten vor der Öffnung.")
    m2.metric("Schlange bei Öffnung", E.zahl(float(o.q_oeffnung), 1), help="Besucher.")
    m3.metric("Kosten je Besucher (Öffnung)", E.zahl(float(o.kosten), 1), help="Zeit plus Wartekosten.")
    st.plotly_chart(V.oeffnung(o), width="stretch", key="oeffnung_chart")
    _melde(E.verdict_oeffnung(o))

    st.markdown("---")
    with st.expander("🔧 Wie wir das erreichen – vollständiger Methodenvergleich"):
        tab_formel, tab_raster = st.tabs(["Formeln", "🧮 Raster-Gleichgewicht (andere Rechnung)"])
        with tab_formel:
            st.markdown(T.FORMEL_TAB)
            st.markdown(T.LERNEN_ABSATZ)
        with tab_raster:
            erg, ras = _raster_vorstellung(K)
            xo, co, tot_o, ras_o, ab_o = _raster_oeffnung(K)
            zeilen = [
                {"Fall": "Vorstellung", "Kosten je Besucher, Formel": E.zahl(float(v.kosten), 3), "Kosten je Besucher, Raster": E.zahl(erg.c, 3),
                 "Gesamtkosten, Formel": E.zahl(float(v.gesamt), 1), "Gesamtkosten, Raster": E.zahl(erg.zeitkosten, 1), "Abweichungstest (relativ)": f"{erg.abweichung:.1e}"},
                {"Fall": "Öffnung", "Kosten je Besucher, Formel": E.zahl(float(o.kosten), 3), "Kosten je Besucher, Raster": E.zahl(co, 3),
                 "Gesamtkosten, Formel": E.zahl(float(o.gesamt), 1), "Gesamtkosten, Raster": E.zahl(tot_o, 1), "Abweichungstest (relativ)": f"{ab_o:.1e}"},
            ]
            st.dataframe(zeilen, hide_index=True, width="stretch")
            st.markdown(f"Rasterbreite {E.zahl(ras.dt, 3)} Zeiteinheiten. Der Abweichungstest rechnet die Kosten jedes Faches mit einer anderen Funktion nach als der Löser und meldet den größten relativen Abstand "
                        "der genutzten Fächer vom Kostenniveau." + " Die Raten der Rasterrechnung sind über je zwei Fächer gemittelt (das Raster-Gleichgewicht springt von Fach zu Fach um den Mittelwert; Rastermerkmal).")
            st.plotly_chart(V.raster_vergleich(ras, erg.x, v), width="stretch", key="raster_chart")

# =====================================================================================================================================================
# Reiter 2: Eingriffe
# =====================================================================================================================================================

elif ansicht == "eingriffe":
    v = E.vorstellung(S)
    ohne, mit, ras, toll = _fein(K)
    st.markdown("## 🎯 Ergebnis")
    st.caption("Gleichgewichte auf dem Zeitraster (Besucher im selben Fach: eine Masse in zufälliger Reihenfolge); alle Zahlen sind Modellannahmen.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Zeitkosten ohne Maut", E.zahl(ohne.zeitkosten, 0), help="Summe über alle Besucher (Warten, zu früh, zu spät).")
    m2.metric("Zeitkosten mit feiner Maut", E.zahl(mit.zeitkosten, 0), delta=f"{E.vorzeichen(100 * (mit.zeitkosten / ohne.zeitkosten - 1), 0)} %", delta_color="off")
    m3.metric("Einnahmen der feinen Maut", E.zahl(mit.einnahmen, 0), help="Summe der Maut über alle Besucher.")
    m4.metric("Größte Wartezeit mit Maut", E.zahl(mit.wartezeit_max, 1), help="Zeiteinheiten; ohne Maut: " + E.zahl(ohne.wartezeit_max, 1))
    st.plotly_chart(V.maut(ras, toll, mit.x, ohne.x, F), width="stretch", key="main_chart")
    st.caption("Feine Maut (zeitstetig) und die Ankunftsrate mit und ohne Maut; die gestrichelte Linie ist die Kapazität. Die Raten der Rasterrechnung sind über je zwei Fächer gemittelt (das Raster-Gleichgewicht springt von Fach zu Fach um den Mittelwert; Rastermerkmal).")

    st.markdown("## ❓ Kernfragen")
    st.markdown(T.KERNFRAGEN_EINGRIFFE)
    st.markdown("---")

    st.markdown("### E3: Maut: fein, in Stufen, eine einzige Stufe")
    _melde(E.verdict_maut_fein(F, mit, ohne.zeitkosten, ohne.c, mit.c))
    with st.spinner("Rechne Stufen …"):
        reihe = _stufen_reihe(K, S.lage)
        e_st, ras_st, toll_st = _stufen_einzeln(K, float(S.sw), S.lage)
    st.plotly_chart(V.anteile(reihe, S.sw, "Maut in Stufen: Anteil am Gewinn der feinen Maut", "Stufenbreite (Zeiteinheiten)", C.COLOR_TOLL), width="stretch", key="stufen_chart")
    _melde(E.verdict_stufen(reihe, S.lage))
    st.plotly_chart(V.maut(ras_st, toll_st, e_st.x, ohne.x, F), width="stretch", key="stufen_maut_chart")
    st.caption(f"Die gewählte Stufenmaut (Breite {S.sw}): Maut und Ankunftsrate. Größte Wartezeit {E.zahl(e_st.wartezeit_max, 1)}, Einnahmen {E.zahl(e_st.einnahmen, 0)}.")

    e1, ras1, toll1 = _einstufig(K, S.h1, S.b1, S.w1)
    _melde(E.verdict_einstufig(e1, S.h1, S.b1, S.w1, mit.zeitkosten, E.bestes_einstufig(F)))
    st.plotly_chart(V.maut(ras1, toll1, e1.x, ohne.x, F), width="stretch", key="einstufig_chart")

    st.markdown("### E4: Zeitfenster-Tickets")
    with st.spinner("Rechne Fenster …"):
        fr = _fenster_reihe(K)
        ef, ras_f = _fenster_einzeln(K, float(S.tw))
    st.plotly_chart(V.anteile(fr, S.tw, "Zeitfenster-Tickets: Anteil am möglichen Gewinn", "Fensterbreite (Zeiteinheiten)"), width="stretch", key="fenster_chart")
    _melde(E.verdict_fenster(fr, S.tw))
    st.plotly_chart(V.fenster_rate(ras_f, ef.x, ohne.x, float(S.tw), F, float(v.t_start)), width="stretch", key="fenster_rate_chart")
    st.caption("Ankunftsrate mit Tickets der gewählten Breite gegen freie Ankunft. Bei breiten Fenstern steht die Masse am Anfang jedes Fensters (Annahme: Besucher im Fach eine Masse; mit Streuung im Fenster nicht gemessen). Die Raten der Rasterrechnung sind über je zwei Fächer gemittelt (das Raster-Gleichgewicht springt von Fach zu Fach um den Mittelwert; Rastermerkmal).")

    st.markdown("---")
    with st.expander("🔧 Wie wir das erreichen – vollständiger Methodenvergleich"):
        st.markdown(T.MAUT_TAB)
        zeilen = [{"Verfahren": "keine Maut", "Zeitkosten": E.zahl(ohne.zeitkosten, 0), "Anteil am möglichen Gewinn": "0 %" if abs(ohne.anteil) < 5e-4 else E.prozent(ohne.anteil, 1),
                   "Einnahmen": "0"},
                  {"Verfahren": "feine Maut", "Zeitkosten": E.zahl(mit.zeitkosten, 0), "Anteil am möglichen Gewinn": E.prozent(mit.anteil, 1), "Einnahmen": E.zahl(mit.einnahmen, 0)},
                  {"Verfahren": f"Stufen der Breite {S.sw}", "Zeitkosten": E.zahl(e_st.zeitkosten, 0), "Anteil am möglichen Gewinn": E.prozent(e_st.anteil, 1), "Einnahmen": E.zahl(e_st.einnahmen, 0)},
                  {"Verfahren": "eine Stufe (Regler)", "Zeitkosten": E.zahl(e1.zeitkosten, 0), "Anteil am möglichen Gewinn": E.prozent(e1.anteil, 1), "Einnahmen": E.zahl(e1.einnahmen, 0)},
                  {"Verfahren": f"Tickets der Breite {S.tw}", "Zeitkosten": E.zahl(ef.zeitkosten, 0), "Anteil am möglichen Gewinn": E.prozent(ef.anteil, 1), "Einnahmen": "0"}]
        st.dataframe(zeilen, hide_index=True, width="stretch")
        st.caption(f"Größter Abweichungstest über diese Gleichgewichte: {max(ohne.abweichung, mit.abweichung, e_st.abweichung, e1.abweichung):.1e} (relativ). "
                   "Die Zeile „eine Stufe“ ist ein Regler, nicht die beste; die beste einstufige Maut steht im Standardfall im Verdikt oben.")

# =====================================================================================================================================================
# Reiter 3: Wer verliert?
# =====================================================================================================================================================

else:
    tp = E.typen_von(S)
    with st.spinner("Rechne das Gleichgewicht der zwei Typen …"):
        a = _typen_instanz((tp.anteil, tp.t1, tp.t2))
    z = Fz.typen_zaehlung()
    r = _endlich(S.ne, S.ea, S.eb)

    st.markdown("## 🎯 Ergebnis")
    st.caption("E5: eine Instanz mit zwei Typen (live gerechnet) und 500 vorgerechnete zufällige Instanzen; E6: wenige Besucher mit zufälliger Bedienzeit (live). Alle Zahlen sind Modellannahmen.")
    m1, m2, m3, m4 = st.columns(4)
    if a is not None:
        m1.metric("Preis der Anarchie (zwei Typen)", E.zahl(a.poa, 2), help="Zeitkosten im Gleichgewicht durch Zeitkosten des Optimums ohne Schlange, gleiche Besucherzahlen.")
        m2.metric("Vermiedene Zeitkosten mit Maut", E.prozent(a.gewinn, 0), help="Anteil der Zeitkosten im Gleichgewicht, den die Maut vermeidet.")
    else:
        m1.metric("Preis der Anarchie (zwei Typen)", "–")
        m2.metric("Vermiedene Zeitkosten mit Maut", "–")
    m3.metric(f"Preis der Anarchie, N = {r['N']} (Fahrplan)", E.zahl(r["poa_fahrplan"], 2), help="Gegen den besten festen Fahrplan.")
    m4.metric(f"Preis der Anarchie, N = {r['N']} (Online)", E.zahl(r["poa_online"], 2), help="Gegen die Planerin mit Online-Steuerung.")

    st.markdown("## ❓ Kernfragen")
    st.markdown(T.KERNFRAGEN_VERLIERER)
    st.markdown("---")

    st.markdown("### E5: Verschiedene Besucher: Wer zahlt mit Maut drauf?")
    _melde(E.verdict_typen_instanz(a, tp))
    if a is not None:
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(V.typen_kosten(a), width="stretch", key="typen_kosten_chart")
        with c2:
            st.plotly_chart(V.typen_ankunft(a, TY.raster_fuer(tp)), width="stretch", key="typen_ankunft_chart")
        st.caption(f"Gleichgewicht ohne Maut (Linien) und Optimum mit Maut (gestrichelt). Abweichungstest: {a.pruefung_gg:.1e} (ohne Maut), {a.pruefung_maut:.1e} (mit Maut), relativ. Die Raten der Rasterrechnung sind über je zwei Fächer gemittelt (das Raster-Gleichgewicht springt von Fach zu Fach um den Mittelwert; Rastermerkmal).")
    st.markdown("**Zufällige Instanzen (vorgerechnet, eingefroren)**")
    _melde(E.verdict_typen_tabelle(z))
    g = [r_["poa"] for r_ in Fz.typen()["zeilen"] if r_["geloest"]]
    st.plotly_chart(V.poa_histogramm(g), width="stretch", key="poa_chart")
    tab_s = [{"Schwelle der Mehrkosten": E.prozent(x["schwelle"], 1), "Instanzen mit mindestens einem Verlierer (ohne Rückverteilung)": x["ohne"], "davon beide Typen": x["beide"],
              "mit gleicher Rückzahlung": x["mit"]} for x in _schwellen()]
    st.dataframe(tab_s, hide_index=True, width="stretch")
    st.caption("Die Zahl der Verlierer hängt an der Schwelle, ab der Mehrkosten zählen (Rasterfehler); Zeilen unter 1 % sind weniger belastbar.")

    st.markdown("### E6: Und bei wenigen Besuchern?")
    _melde(E.verdict_endlich(r))
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(V.endlich(r), width="stretch", key="endlich_chart")
    with c2:
        st.plotly_chart(V.poa_endlich(r), width="stretch", key="poa_endlich_chart")
    st.caption("Links: die Gleichgewichtsverteilung der Ankunftszeit eines Besuchers (Wahrscheinlichkeit je Zeiteinheit); rechts der Preis der Anarchie nach beiden Definitionen des Optimums, Marke bei 2.")
    with st.spinner("Rechne N = 2 bis 10 …"):
        zeilen_n = _endlich_tabelle(S.ea, S.eb)
    st.dataframe([{"N": x["N"], "Kosten je Besucher": E.zahl(x["kosten"], 3), "Preis der Anarchie (Online)": E.zahl(x["poa_online"], 2),
                   "Preis der Anarchie (Fahrplan)": E.zahl(x["poa_fahrplan"], 2), "Anteil der Ankünfte vor der Öffnung": E.prozent(x["anteil_vor"], 0)} for x in zeilen_n],
                 hide_index=True, width="stretch")

    st.markdown("---")
    with st.expander("🔧 Wie wir das erreichen – vollständiger Methodenvergleich"):
        tab_typen, tab_endlich, tab_atomar = st.tabs(["Zwei Typen", "🎲 Wenige Besucher (Simulation live)", "Atomares Spiel (Aufzählung)"])
        with tab_typen:
            st.markdown(T.TYPEN_TAB)
        with tab_endlich:
            st.markdown(T.ENDLICH_TAB)
            schluessel = (S.ne, S.ea, S.eb, S.seed)
            if st.button(f"Simulation starten ({E.punkt(C.SIM_LAEUFE)} Läufe)", key="sim_start"):
                st.session_state["sim_fertig"] = schluessel
            if st.session_state.get("sim_fertig") == schluessel:
                with st.spinner("Simuliere …"):
                    mittel, se = _simulation(S.ne, S.ea, S.eb, S.seed)
                _melde(E.verdict_simulation(mittel, se, r["c"], C.SIM_LAEUFE, S.seed))
        with tab_atomar:
            st.markdown(T.ATOMAR_TAB)
            _melde(E.verdict_atomar(Fz.atomar_zaehlung()))
            st.dataframe([{"N": x["N"], "Modus": x["modus"], "α": x["alpha"], "β": x["beta"], "γ": x["gamma"], "Maut": "ja" if x["maut"] else "nein",
                           "Belegungen": x["profile"], "reine Gleichgewichte": x["n_gg"]} for x in Fz.atomar()["zeilen"]], hide_index=True, width="stretch")

# =====================================================================================================================================================
# Für alle Reiter
# =====================================================================================================================================================

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown("**Annahmen des Modells**")
    st.markdown("\n".join(f"{i}. {t}" for i, t in enumerate(T.ANNAHMEN, 1)))
    st.markdown(T.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/ankunftszeit-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind die Besucherzahl $N$, die Kapazität $s$ des Einlasses, die Kostensätze $\alpha$ (Warten), $\beta$ (zu früh) und $\gamma$ (zu spät) mit $\alpha>\beta$ und die Wunschzeit $t^*=0$. Gesucht sind im Gleichgewicht die Ankunftsraten, die Kosten je Besucher, das Optimum ohne Schlange und die Maut, die die Schlange beseitigt. Die ersten fünf Formeln gelten für gleiche Besucher im Fluidmodell, die sechste misst den Gewinn eines Eingriffs, die letzte gilt für wenige Besucher mit zufälliger Bedienzeit.

| Symbol | Bedeutung |
|---|---|
| $N$, $s$ | Besucherzahl (als Masse) und Kapazität des Einlasses je Zeiteinheit |
| $\alpha$, $\beta$, $\gamma$ | Kostensätze je Zeiteinheit: Warten, zu früh, zu spät (Abfertigung vor bzw. nach der Wunschzeit) |
| $t^*$ | Wunschzeit (hier 0) |
| $\delta=\beta\gamma/(\beta+\gamma)$ | Hilfsgröße aus $\beta$ und $\gamma$ (für Optimum und Gleichgewicht) |
| $c$ | Kosten je Besucher im Gleichgewicht (im letzten Block: das Kostenniveau) |
| $t_s$, $t_e$ | Beginn und Ende der Schlange (Ankunftszeit des ersten und des letzten Besuchers) |
| $r_1$, $r_2$, $r$ | Ankunftsraten: früh und spät bei offenem Einlass, konstant bei geschlossenem Tor |
| $q(0)$ | Schlange zur Öffnung |
| $\tau(t)$ | Maut zur Ankunftszeit $t$ |
| $Z_{\text{ohne}}$, $Z_{\text{mit}}$, $Z_{\text{Optimum}}$ | Zeitkosten aller Besucher ohne Eingriff, mit Eingriff und im Optimum ohne Schlange |
| $p_k$, $\mu$, $K$ | Wahrscheinlichkeit, zum Rasterpunkt $k$ zu kommen; Bedienrate; $K=(\alpha+\beta)/\mu$ |
| $\text{Basis}_k$ | Kosten eines Besuchers zum Rasterpunkt $k$, soweit sie nur von früheren Ankünften abhängen |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/ankunftszeit-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    for block in T.MATHE_BLOECKE:
        st.latex(block)
    st.markdown(T.MATHE_NACH)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zum Thema: [Freizeit und Veranstaltungen](https://sebastianhanisch.net/freizeit-veranstaltungen.html)."
)
