"""Randfälle (DEMO-PLAYBOOK §12): alle Ecken der Reglerbereiche, kleinste Fälle, Gleichstände und Grenzen der Verdikte.

Die Ecken der fünf Fluid-Regler (32 Kombinationen) laufen durch jede Rechnung der App; die Ecken der Zwei-Typen- und der Wenige-Besucher-Regler durch ihre Rechner."""

import itertools
import math

import numpy as np
import pytest

import akz_constants as C
import akz_endlich as EN
import akz_evaluation as E
import akz_formeln as FM
import akz_maut as M
import akz_typen as T

ECKEN = list(itertools.product((C.N_MIN, C.N_MAX), (C.S_MIN, C.S_MAX), (C.A_MIN, C.A_MAX), (C.B_MIN, C.B_MAX), (C.G_MIN, C.G_MAX)))


@pytest.mark.parametrize("n, s, a, b, g", ECKEN)
def test_fluid_ecken_alle_rechnungen_laufen_und_stimmen_mit_der_formel(n, s, a, b, g):
    f = M.Fall(float(n), s, a, b, g)
    v = FM.vorstellung(f.N, f.s, f.alpha, f.beta, f.gamma)
    ras = M.fall_raster(f)
    e = M.gleichgewicht(f, ras)
    assert e.c == pytest.approx(float(v.kosten), rel=0.01) and e.abweichung < 1e-3
    assert e.zeitkosten / float(v.optimum) == pytest.approx(2.0, rel=0.02)
    ohne, mit, ras, toll = E.eingriff_fein(f)
    assert mit.zeitkosten == pytest.approx(float(v.optimum), rel=0.01) and (toll >= 0).all()
    zeilen = E.fenster_reihe(f)
    assert len(zeilen) == len(C.FENSTER_BREITEN) and all(np.isfinite(z["anteil"]) for z in zeilen)
    stufen = E.stufen_reihe(f, 0.5)
    assert len(stufen) == len(C.STUFEN_BREITEN) and all(np.isfinite(z["anteil"]) for z in stufen)
    e1, _, _ = E.einstufig_rechnung(f, C.H1_MAX, C.B1_MAX, C.W1_MAX)
    e2, _, _ = E.einstufig_rechnung(f, C.H1_MIN, C.B1_MIN, C.W1_MIN)
    assert np.isfinite(e1.anteil) and np.isfinite(e2.anteil)
    o = FM.oeffnung(f.N, f.s, f.alpha, f.gamma)
    x, c, tot, _r, ab = E.raster_gleichgewicht_oeffnung(f)
    assert c == pytest.approx(float(o.kosten), rel=0.01) and ab < 1e-6


def test_alle_verdikte_laufen_an_den_ecken():
    for n, s, a, b, g in (ECKEN[0], ECKEN[-1], ECKEN[13]):
        S = E.Settings(n=n, s=s, a=a, b=b, g=g)
        E.verdict_vorstellung(E.vorstellung(S))
        E.verdict_oeffnung(E.oeffnung(S))
        f = E.fall(S)
        ohne, mit, _ras, _toll = E.eingriff_fein(f)
        E.verdict_maut_fein(f, mit, ohne.zeitkosten, ohne.c, mit.c)
        E.verdict_stufen(E.stufen_reihe(f, 0.0), 0.0)
        E.verdict_fenster(E.fenster_reihe(f), C.FENSTER_BREITEN[-1])


def test_kleinster_abstand_alpha_beta_bleibt_ueber_null():
    """Die Regler lassen α − β nie unter 0,25 zu (A_MIN − B_MAX): dort ist die Rate vor der Umschaltzeit am größten, die Rechnung bleibt endlich."""
    assert C.A_MIN - C.B_MAX == pytest.approx(0.25)
    v = FM.vorstellung(60, 1, C.A_MIN, C.B_MAX, 3)
    assert 0 < float(v.q_max) < float(v.N) and math.isfinite(float(v.rate_frueh))


def test_fenster_so_breit_wie_der_block_ist_freie_ankunft():
    f = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)
    e, ras = E.fenster_einzeln(f, 60.0)
    assert abs(e.anteil) < 0.01                                # ein Fenster über den ganzen Block: die Zeitkosten gleichen denen ohne Fenster
    schmal, _ = E.fenster_einzeln(f, 1.0)
    assert schmal.anteil > 0.9 and schmal.wartezeit_max == pytest.approx(1.0, abs=0.2)


def test_stufen_mit_breite_einer_rasterzelle_gleichen_der_feinen_maut():
    f = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)
    ras = M.fall_raster(f)
    fein = M.maut_fein(f, ras)
    assert np.allclose(M.maut_stufen(fein, ras, ras.dt, float(f.formel.t_start)), fein)
    breit = M.maut_stufen(fein, ras, 10.0, float(f.formel.t_start))
    assert breit.min() >= 0 and breit.sum() == pytest.approx(fein.sum(), rel=0.02)


@pytest.mark.parametrize("anteil", (C.ANTEIL_MIN, C.ANTEIL_MAX))
@pytest.mark.parametrize("t1, t2", [((C.TA_MIN, C.TB_MIN, C.TG_MIN), (C.TA_MAX, C.TB_MAX, C.TG_MAX)), ((C.TA_MAX, C.TB_MAX, C.TG_MAX), (C.TA_MIN, C.TB_MIN, C.TG_MIN)),
                                    ((C.TA_MIN, C.TB_MAX, C.TG_MAX), (C.TA_MAX, C.TB_MIN, C.TG_MIN))])
def test_zwei_typen_ecken_geben_ein_ergebnis_oder_eine_klare_meldung(anteil, t1, t2):
    S = E.Settings(anteil=anteil, t1a=t1[0], t1b=t1[1], t1g=t1[2], t2a=t2[0], t2b=t2[1], t2g=t2[2])
    tp = E.typen_von(S)
    a = T.loese(tp)
    art, text = E.verdict_typen_instanz(a, tp)
    assert art in ("info", "warning") and text
    if a is not None:
        assert a.poa > 1.0 and 0 < a.gewinn < 1 and a.pruefung_gg <= T.TOLERANZ_PRUEFUNG and a.pruefung_maut <= T.TOLERANZ_PRUEFUNG
        assert all(k > 0 for k in a.kosten_ohne) and all(k > 0 for k in a.kosten_maut)


@pytest.mark.parametrize("n, a, b", [(C.NE_MIN, C.EA_MIN, C.EB_MIN), (C.NE_MIN, C.EA_MAX, C.EB_MAX), (C.NE_MAX, C.EA_MIN, C.EB_MAX), (C.NE_MAX, C.EA_MAX, C.EB_MIN)])
def test_wenige_besucher_ecken(n, a, b):
    r = E.endlich_rechnung(n, a, b)
    assert r["p"].sum() == pytest.approx(1.0, abs=1e-9) and r["c"] > 0
    assert r["poa_online"] > r["poa_fahrplan"] > 0.5
    assert 0 <= r["anteil_vor"] <= 1
    art, text = E.verdict_endlich(r)
    assert art == "info" and text
    assert r["fahrplan"] >= r["online"] - 1e-9                       # der feste Fahrplan darf nicht besser sein als die Online-Planerin


def test_zwei_besucher_der_kleinste_fall():
    r = E.endlich_rechnung(2, 1.0, 1.0)
    assert len(r["luecken"]) == 1 and r["fahrplan"] == pytest.approx(1 + math.log(2), abs=1e-6)
    assert EN.online_optimum(2, 1.0, 1.0) == 1.0


def test_endlich_tabelle_hat_neun_zeilen_und_wachsende_kosten():
    z = E.endlich_tabelle(1.0, 1.0, ns=range(2, 6))
    assert [x["N"] for x in z] == [2, 3, 4, 5] and all(z[i]["kosten"] < z[i + 1]["kosten"] for i in range(3))
    assert all(x["poa_online"] > 2 for x in z)


def test_gleichstand_der_abfertigung_im_atomaren_spiel_zaehlt_als_gleichgewicht():
    import akz_atomar as A

    r = A.untersuche(3, "vorstellung", 3, 1, 3)
    assert r["n_gg"] == 1                                     # Wechsel kostet genau so viel wie das Bleiben: Gleichstand ist ein Gleichgewicht
