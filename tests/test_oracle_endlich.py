"""Orakel 3: endlich viele Besucher mit exponentieller Bedienzeit. (a) Die Kostenfunktion c_k(p) der Demo (Vorwärtsrechnung über Zustände) gegen eine Aufzählung aller Ankunftsmuster der anderen
mit **anderer** Zeitentwicklung (Matrixexponential des Sterbeprozesses statt des Poisson-Kerns der Demo). (b) N = 2 gegen die geschlossene Formel c = (β/μ)·√(1 + 2α/β) (Preis der Anarchie
2·√(1 + 2α/β) gegen die Online-Planerin). (c) Gleichgewicht gegen die Ereignissimulation als Band. (d) Das Gleichgewicht besteht den Abweichungstest über c_k."""

import itertools
import math

import numpy as np
import pytest
from scipy.linalg import expm

import akz_endlich as EN
import akz_rng as R


def _sterbe_generator(N, mu):
    Q = np.zeros((N + 1, N + 1))
    for n in range(1, N + 1):
        Q[n, n - 1] = mu
        Q[n, n] = -mu
    return Q


def kosten_aufzaehlung(p, N, alpha, beta, mu, t0, dt):
    """c_k(p) durch Aufzählung aller Tupel der Atome der N−1 anderen; Zeitentwicklung des Systems mit expm."""
    K = len(p)
    ev = expm(_sterbe_generator(N, mu) * dt)
    c = np.zeros(K)
    for k in range(K):
        for tup in itertools.product(range(K), repeat=N - 1):
            w = math.prod(p[x] for x in tup)
            if w == 0.0:
                continue
            zaehl = np.bincount(tup, minlength=K)
            verteilung = np.zeros(N + 1)
            verteilung[0] = 1.0
            gesehen = 0.0
            for kk in range(K):
                if kk == k:
                    gesehen = float(verteilung @ np.arange(N + 1)) + zaehl[kk] / 2.0     # Gleichzeitige: im Mittel die Hälfte davor
                if zaehl[kk]:
                    neu = np.zeros_like(verteilung)
                    neu[zaehl[kk]:] = verteilung[: N + 1 - zaehl[kk]]
                    verteilung = neu
                if t0 + kk * dt >= -1e-12:
                    verteilung = verteilung @ ev
            tk = t0 + k * dt
            c[k] += w * (alpha * max(-tk, 0.0) + beta * max(tk, 0.0) + (alpha + beta) / mu * gesehen)
    return c


@pytest.mark.parametrize("N, K, nr", [(3, 6, 0), (3, 6, 1), (3, 5, 2), (4, 5, 3), (4, 4, 4)])
def test_kostenfunktion_gleicht_der_aufzaehlung_aller_muster(N, K, nr):
    u = R.gleich(R.schluessel(9091, nr), K + 3)
    p = u[:K] / u[:K].sum()
    alpha, beta, mu = 0.8 + 1.6 * u[K], 0.5 + 1.0 * u[K + 1], 0.7 + 0.8 * u[K + 2]
    dt, t0 = 0.9, -2 * 0.9
    assert EN.kosten_vektor(p, N, alpha, beta, mu, t0, dt) == pytest.approx(kosten_aufzaehlung(p, N, alpha, beta, mu, t0, dt), abs=1e-9)


@pytest.mark.parametrize("alpha, beta", [(1.0, 1.0), (2.0, 1.0), (1.0, 2.0)])
def test_n2_gleicht_der_geschlossenen_formel(alpha, beta):
    mu, dt = 1.0, 0.05
    t0 = -math.ceil((2 * beta * 2 / alpha + 3) / dt) * dt
    c, _p = EN.gleichgewicht(2, alpha, beta, mu, t0, dt, int((10 - t0) / dt) + 1)
    assert c == pytest.approx(beta / mu * math.sqrt(1 + 2 * alpha / beta), rel=0.003)
    poa = 2 * c / EN.online_optimum(2, beta, mu)
    assert poa == pytest.approx(2 * math.sqrt(1 + 2 * alpha / beta), rel=0.003)


def test_gleichgewicht_besteht_den_abweichungstest_und_hat_masse_eins():
    N, alpha, beta, mu, dt = 4, 1.0, 1.0, 1.0, 0.1
    t0 = -math.ceil((2 * beta * N / alpha + 3) / dt) * dt
    K = int((2 * N + 8 - t0) / dt) + 1
    c, p = EN.gleichgewicht(N, alpha, beta, mu, t0, dt, K)
    assert p.sum() == pytest.approx(1.0, abs=1e-9)
    ck = EN.kosten_vektor(p, N, alpha, beta, mu, t0, dt)
    benutzt = p > 1e-12
    assert np.abs(ck[benutzt] / c - 1).max() < 1e-4
    assert (ck[~benutzt] / c).min() > 1 - 1e-4


def test_gleichgewicht_gleicht_der_ereignissimulation_als_band():
    N, alpha, beta, mu, dt = 3, 1.0, 1.0, 1.0, 0.1
    t0 = -math.ceil((2 * beta * N / alpha + 3) / dt) * dt
    K = int((2 * N + 8 - t0) / dt) + 1
    c, p = EN.gleichgewicht(N, alpha, beta, mu, t0, dt, K)
    mittel, se = EN.simulation(p, N, alpha, beta, mu, t0, dt, 40000, 777)
    assert abs(mittel - c) < 4 * se + 0.003
    # ein erzwungenes, ungenutztes Atom kostet gemäß c_k (Abweichungstest in der Simulation)
    ck = EN.kosten_vektor(p, N, alpha, beta, mu, t0, dt)
    k = int(np.argmax(p > 1e-12)) - 3
    m2, se2 = EN.simulation(p, N, alpha, beta, mu, t0, dt, 40000, 778, erzwungen=k)
    assert abs(m2 - ck[k]) < 4 * se2 + 0.003


def test_fahrplan_ist_nicht_schlechter_als_der_gleichgewichtsfahrplan_und_die_definition_aendert_die_zahl():
    N, alpha, beta, mu = 4, 1.0, 1.0, 1.0
    fahrplan, luecken = EN.bester_fahrplan(N, alpha, beta, mu)
    online = EN.online_optimum(N, beta, mu)
    assert online < fahrplan                                           # die Online-Planerin darf mehr: kleinere Kosten
    assert EN.fahrplan_kosten(luecken, N, alpha, beta, mu) == pytest.approx(fahrplan)
    assert EN.fahrplan_kosten([0.0] * (N - 1), N, alpha, beta, mu) > fahrplan   # alle gleichzeitig ist schlechter als der gefundene Fahrplan
