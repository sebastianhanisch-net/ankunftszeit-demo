"""Orakel 4: die Maut aus den Dualwerten des Transportproblems gegen eine unabhängige Abweichungsprüfung (Lindley-Form der Schlange, siehe test_oracle_fluid); Einnahmen gegen den
Unterschied der Zeitkosten; zwei Besuchertypen gegen Umbenennen der Typen und gegen den Fall zweier gleicher Typen (dort muss der Einklassen-Wert herauskommen)."""

import numpy as np
import pytest

import akz_evaluation as E
import akz_fluid as F
import akz_maut as M
import akz_typen as T


def zeitkosten_typ(x_gesamt, typ, ras, s, tstar=0.0):
    """Unabhängige Zeitkosten (ohne Maut) eines Besuchers vom Typ (α, β, γ) je Fach bei Gesamtfluss `x_gesamt` (Fachmitte, halbe Fachmasse davor)."""
    alpha, beta, gamma = typ
    cum_vor = np.cumsum(x_gesamt) - x_gesamt
    g_anfang = cum_vor - s * ras.anfang
    min_bis = np.minimum.accumulate(g_anfang)
    g_mitte = cum_vor + x_gesamt / 2 - s * ras.mitte
    q = g_mitte - np.minimum(min_bis, g_mitte)
    d = ras.mitte + q / s
    return alpha * q / s + beta * np.maximum(tstar - d, 0) + gamma * np.maximum(d - tstar, 0)


INSTANZEN = [
    T.Typen(0.5, (2.5, 0.5, 4.0), (1.5, 1.05, 1.5)),
    T.Typen(0.3, (3.0, 0.6, 3.0), (1.0, 0.3, 2.0)),
    T.zufaellige_instanz(20261207, 3),
    T.zufaellige_instanz(20261208, 17),
]


@pytest.mark.parametrize("tp", INSTANZEN)
def test_maut_aus_den_dualwerten_besteht_die_unabhaengige_abweichungspruefung(tp):
    a = T.loese(tp)
    assert a is not None
    ras = T.raster_fuer(tp)
    types = tp.types
    X, preis = a.optimum
    xo = X.sum(axis=0)
    assert (xo / ras.dt).max() <= tp.s * (1 + 1e-6)                     # keine Schlange mit Maut
    for i, typ in enumerate(types):
        c = zeitkosten_typ(xo, typ, ras, tp.s) + preis
        benutzt = X[i] > 1e-9
        assert np.abs(c[benutzt] / a.kosten_maut[i] - 1).max() < 0.03
        assert (c[~benutzt] / a.kosten_maut[i]).min() > 1 - 0.03


@pytest.mark.parametrize("tp", INSTANZEN)
def test_gleichgewicht_ohne_maut_besteht_die_unabhaengige_abweichungspruefung(tp):
    a = T.loese(tp)
    ras = T.raster_fuer(tp)
    x = a.typ_mit_gg.x
    xg = x.sum(axis=0)
    for i, typ in enumerate(tp.types):
        c = zeitkosten_typ(xg, typ, ras, tp.s)
        benutzt = x[i] > 1e-9
        assert np.abs(c[benutzt] / a.kosten_ohne[i] - 1).max() < 0.03
        assert (c[~benutzt] / a.kosten_ohne[i]).min() > 1 - 0.03


@pytest.mark.parametrize("tp", INSTANZEN[:2])
def test_einnahmen_sind_der_unterschied_der_kosten_mit_und_ohne_zeitkosten(tp):
    a = T.loese(tp)
    ras = T.raster_fuer(tp)
    X, preis = a.optimum
    xo = X.sum(axis=0)
    zeit_opt = sum(float((X[i] * zeitkosten_typ(xo, typ, ras, tp.s)).sum()) for i, typ in enumerate(tp.types))
    ist = [float(a.typ_mit_gg.x[i].sum()) for i in range(2)]
    gesamt_mit = sum(a.kosten_maut[i] * ist[i] for i in range(2))
    assert gesamt_mit == pytest.approx(zeit_opt + a.einnahmen, rel=0.01)
    assert a.einnahmen == pytest.approx(float((xo * preis).sum()))
    assert a.rueckzahlung == pytest.approx(a.einnahmen / sum(ist))


def test_typen_umbenennen_aendert_die_kennzahlen_nicht():
    tp = INSTANZEN[1]
    sw = T.Typen(1 - tp.anteil, tp.t2, tp.t1)
    a, b = T.loese(tp), T.loese(sw)
    assert a.poa == pytest.approx(b.poa, rel=0.01) and a.gewinn == pytest.approx(b.gewinn, rel=0.01)
    assert a.kosten_ohne[0] == pytest.approx(b.kosten_ohne[1], rel=0.01) and a.kosten_maut[1] == pytest.approx(b.kosten_maut[0], rel=0.01)


def test_zwei_gleiche_typen_geben_den_wert_des_einklassenmodells():
    tp = T.Typen(0.5, (2.0, 1.0, 3.0), (2.0, 1.0, 3.0))
    a = T.loese(tp)
    f = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)
    ein = M.gleichgewicht(f, M.fall_raster(f))
    assert a.kosten_ohne[0] == pytest.approx(ein.c, rel=0.01) and a.kosten_ohne[1] == pytest.approx(ein.c, rel=0.01)
    assert a.poa == pytest.approx(2.0, abs=0.03)
    assert not any(a.verlierer_ohne) and not any(a.verlierer_mit)


def test_feine_maut_einnahmen_gleichen_dem_unterschied_der_zeitkosten_und_jeder_zahlt_gleich_viel():
    for f in (M.Fall(60.0, 1.0, 2.0, 1.0, 3.0), M.Fall(90.0, 1.5, 3.0, 0.5, 1.5), M.Fall(35.0, 0.75, 4.0, 1.2, 5.0)):
        ohne, mit, ras, toll = E.eingriff_fein(f)
        assert abs(mit.einnahmen - (ohne.zeitkosten - mit.zeitkosten)) < 0.005 * ohne.zeitkosten          # Rasterfehler der Zeitkosten ohne Maut
        assert mit.c == pytest.approx(ohne.c, rel=0.005)               # Zeit plus Maut je Besucher wie ohne Maut (vor der Verwendung der Einnahmen)
        assert mit.wartezeit_max < 1e-4 and mit.zeitkosten == pytest.approx(float(f.formel.optimum), rel=0.005)
        assert (mit.x / ras.dt).max() <= f.s * (1 + 1e-3)
        assert F.abweichung(mit.x, (mit.c,), [f.typ], ras, f.s, F.OFFEN, f.tstar, toll) < 1e-6
