"""Orakel 1: das Gleichgewicht des Fluidmodells aus der geschlossenen Formel gegen den Raster-Gleichgewichtslöser der Demo **und** gegen eine unabhängige Kostenrechnung (Lindley-Form der
Schlange mit Anfangs-Kumulierten statt des Vorwärts-Sweeps der Demo): genutzte Fächer gleich teuer, ungenutzte nicht billiger. Dazu Eigenschaftstests (Skalierung, Verschiebung, Maut null)."""

import numpy as np
import pytest

import akz_fluid as F
import akz_formeln as FM
import akz_maut as M
import akz_rng as R


def _zufallsfall(nr):
    u = R.gleich(R.schluessel(424242, nr), 5)
    return M.Fall(float(round(20 + 100 * u[0])), 0.5 + 1.5 * u[1], 1.5 + 3.5 * u[2], 0.25 + 1.0 * u[3], 0.5 + 5.5 * u[4])


def kosten_lindley(x, ras, f, toll=None):
    """Unabhängige Kosten eines Besuchers, der in Fach j ankommt (Fachmitte, die halbe Fachmasse davor): Schlange q = g(t) − min g über frühere Fachanfänge, g(t) = A(t) − s·t."""
    t_start = ras.anfang
    cum_vor = np.cumsum(x) - x
    g_anfang = cum_vor - f.s * t_start
    min_bis = np.minimum.accumulate(g_anfang)
    t = ras.mitte
    g_mitte = cum_vor + x / 2 - f.s * t
    q = g_mitte - np.minimum(min_bis, g_mitte)
    d = t + q / f.s
    c = f.alpha * q / f.s + f.beta * np.maximum(f.tstar - d, 0) + f.gamma * np.maximum(d - f.tstar, 0)
    return c if toll is None else c + toll


@pytest.mark.parametrize("nr", range(30))
def test_raster_gleichgewicht_gleicht_formel_und_besteht_die_unabhaengige_abweichungspruefung(nr):
    f = _zufallsfall(nr)
    v = FM.vorstellung(f.N, f.s, f.alpha, f.beta, f.gamma)
    ras = M.fall_raster(f)
    e = M.gleichgewicht(f, ras)
    assert e.c == pytest.approx(float(v.kosten), rel=0.005)
    assert e.x.sum() == pytest.approx(f.N, rel=0.005)          # die Bisektion endet auf der Seite „zu viel Masse“ (hi)
    assert e.zeitkosten == pytest.approx(float(v.gesamt), rel=0.01)
    c = kosten_lindley(e.x, ras, f)
    benutzt = e.x > 1e-9
    assert np.abs(c[benutzt] / e.c - 1).max() < 0.02
    assert (c[~benutzt] / e.c).min() > 1 - 0.02
    # Der Beginn der Schlange liegt in der Nähe der Formel (Rasterbreite genügt als Band)
    erste = ras.mitte[benutzt][0]
    assert erste == pytest.approx(float(v.t_start), abs=3 * ras.dt)


@pytest.mark.parametrize("nr", range(10))
def test_oeffnung_formel_gegen_raster(nr):
    import akz_evaluation as E

    f = _zufallsfall(100 + nr)
    o = FM.oeffnung(f.N, f.s, f.alpha, f.gamma)
    x, c, tot, ras, ab = E.raster_gleichgewicht_oeffnung(f)
    assert c == pytest.approx(float(o.kosten), rel=0.005)
    assert tot == pytest.approx(float(o.gesamt), rel=0.01)
    assert ab < 1e-6
    benutzt = x > 1e-9
    assert ras.mitte[benutzt][0] == pytest.approx(float(o.t_start), abs=3 * ras.dt)
    # Das Raster-Gleichgewicht springt von Fach zu Fach (Zickzack um den Mittelwert); verglichen wird die mittlere Rate im Inneren des Blocks
    innen = (ras.mitte > float(o.t_start) + 20 * ras.dt) & (ras.mitte < float(o.t_ende) - 20 * ras.dt)
    assert x[innen].sum() / (innen.sum() * ras.dt) == pytest.approx(float(o.rate), rel=0.03)


def test_skalierung_der_kostensaetze_aendert_das_profil_nicht():
    f = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)
    g = M.Fall(60.0, 1.0, 6.0, 3.0, 9.0)
    ras = M.fall_raster(f)
    ef, eg = M.gleichgewicht(f, ras), M.gleichgewicht(g, ras)
    assert np.allclose(ef.x, eg.x, atol=1e-6)
    assert eg.c == pytest.approx(3 * ef.c, rel=1e-6)


def test_besucherzahl_und_kapazitaet_gemeinsam_skaliert_geben_gleiche_kosten_je_besucher():
    a = FM.vorstellung(60, 1, 2, 1, 3)
    b = FM.vorstellung(120, 2, 2, 1, 3)
    assert a.kosten == b.kosten and a.t_start == b.t_start and a.rate_frueh / a.s == b.rate_frueh / b.s
    f, g = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0), M.Fall(120.0, 2.0, 2.0, 1.0, 3.0)
    assert M.gleichgewicht(f, M.fall_raster(f)).c == pytest.approx(M.gleichgewicht(g, M.fall_raster(g)).c, rel=1e-3)


def test_verschiebung_der_wunschzeit_verschiebt_das_profil():
    f, g = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0), M.Fall(60.0, 1.0, 2.0, 1.0, 3.0, 20.0)
    ras_f, ras_g = M.fall_raster(f), M.fall_raster(g)
    assert ras_g.t0 == pytest.approx(ras_f.t0 + 20.0)
    ef, eg = M.gleichgewicht(f, ras_f), M.gleichgewicht(g, ras_g)
    assert np.allclose(ef.x, eg.x, atol=1e-6) and eg.c == pytest.approx(ef.c, rel=1e-9)


def test_maut_null_gibt_das_gleichgewicht_ohne_maut():
    f = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)
    ras = M.fall_raster(f)
    ohne = M.gleichgewicht(f, ras)
    null = M.gleichgewicht(f, ras, np.zeros(ras.K))
    assert np.allclose(ohne.x, null.x, atol=1e-9) and null.c == pytest.approx(ohne.c, rel=1e-9)


def test_alpha_nicht_groesser_als_beta_wird_abgelehnt():
    with pytest.raises(ValueError):
        FM.vorstellung(60, 1, 1, 1, 3)
    with pytest.raises(ValueError):
        FM.vorstellung(60, 1, 1, 2, 3)
