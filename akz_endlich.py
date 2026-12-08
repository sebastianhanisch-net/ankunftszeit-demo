"""Endlich viele Besucher mit exponentieller Bedienung (Modell E; Herkunft des Modells: Juneja/Shimkin, Glazer/Hassin, über den Überblick bzw. Nachbar-Demos gelesen, die
Formeln dieser Datei selbst hergeleitet).

N gleiche Besucher, ein Engpass mit exponentieller Bedienzeit (Rate μ), Abfertigung in der Reihenfolge des Eintreffens, das Tor öffnet bei t = 0, Ankunft davor ist erlaubt.
Kosten eines Besuchers: α · Wartezeit + β · Beginn der Bedienung. Ankunftszeiten sind Rasterpunkte t_k = t0 + k·dt (t = 0 ist ein Rasterpunkt); Gleichstand im selben Rasterpunkt:
zufällige Reihenfolge. Gesucht ist das symmetrische Gleichgewicht: jeder wählt den Rasterpunkt k mit Wahrscheinlichkeit p_k.

Die Kosten eines Besuchers hängen nur von früheren Rasterpunkten und den Gleichzeitigen ab: c_k(p) = Basis_k(p_<k) + K·(N−1)·p_k/2 mit K = (α+β)/μ (der zweite Summand: im Mittel
die Hälfte der Gleichzeitigen steht vor ihm, jeder davon kostet im Mittel K). Daraus folgt das Gleichgewicht durch Vorwärtsrechnung p_k = 2(c − Basis_k)/(K(N−1)); das Niveau c ergibt
sich per Bisektion aus Σp = 1."""

from math import comb, exp, factorial

import numpy as np

import akz_rng as R


def sterbe_kern(nmax: int, mu: float, dt: float) -> np.ndarray:
    """D[n, n′] = P(n′ im System nach dt | n am Anfang): die Zahl der Abfertigungen in dt ist min(Poisson(μ·dt), n)."""
    lam = mu * dt
    D = np.zeros((nmax + 1, nmax + 1))
    pois = [exp(-lam) * lam**r / factorial(r) for r in range(nmax + 1)]
    for n in range(nmax + 1):
        for r in range(n):
            D[n, n - r] += pois[r]
        D[n, 0] += 1.0 - sum(pois[:n])
    return D


def _binom(j, pi, m):
    return comb(j, m) * pi**m * (1 - pi) ** (j - m)


def _anwesende(P):
    return float((P.sum(axis=0) * np.arange(P.shape[1])).sum())


def _ankuenfte(P, N, pi):
    """Zustand (j andere noch nicht eingetroffen, n im System): jeder der j trifft im Rasterpunkt mit Wahrscheinlichkeit pi ein."""
    newP = np.zeros_like(P)
    for j in range(N):
        row = P[j]
        if not row.any():
            continue
        for m in range(j + 1):
            w = _binom(j, pi, m)
            if w:
                newP[j - m, m:] += w * row[: N + 1 - m]
    return newP


def gleichgewicht(N: int, alpha: float, beta: float, mu: float, t0: float, dt: float, K: int, iters: int = 45):
    """Symmetrisches Gleichgewicht (Vorwärtsrechnung, Bisektion auf das Kostenniveau c). Rückgabe (c, p); p hat die Länge K."""
    Ku = (alpha + beta) / mu
    t = t0 + np.arange(K) * dt
    D = sterbe_kern(N, mu, dt)

    def lauf(c):
        p = np.zeros(K)
        P = np.zeros((N, N + 1))
        P[N - 1, 0] = 1.0
        F = 0.0
        for k in range(K):
            basis = alpha * max(-t[k], 0.0) + beta * max(t[k], 0.0) + Ku * _anwesende(P)
            pk = min(2.0 * (c - basis) / (Ku * (N - 1)), 1.0 - F) if basis < c else 0.0
            p[k] = pk
            rem = 1.0 - F
            pi = 0.0 if rem <= 1e-15 else min(pk / rem, 1.0)
            if pi > 0.0:
                P = _ankuenfte(P, N, pi)
            F += pk
            if t[k] >= -1e-12:
                P = P @ D
        return p

    lo, hi = 0.0, beta * N / mu * 4 + alpha * 1.0
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if lauf(mid).sum() < 1.0 - 1e-12:
            lo = mid
        else:
            hi = mid
    c = 0.5 * (lo + hi)
    return c, lauf(c)


def kosten_vektor(p, N: int, alpha: float, beta: float, mu: float, t0: float, dt: float):
    """c_k(p): erwartete Kosten eines Besuchers, der den Rasterpunkt k wählt, wenn die N−1 anderen unabhängig p benutzen (Abweichungstest). Rückgabe c (K,)."""
    K = len(p)
    t = t0 + np.arange(K) * dt
    D = sterbe_kern(N, mu, dt)
    P = np.zeros((N, N + 1))
    P[N - 1, 0] = 1.0
    En = np.zeros(K)
    F = 0.0
    for k in range(K):
        En[k] = _anwesende(P)
        rem = 1.0 - F
        pi = 0.0 if rem <= 1e-15 else min(p[k] / rem, 1.0)
        P = _ankuenfte(P, N, pi)
        F += p[k]
        if t[k] >= -1e-12:
            P = P @ D
    Ku = (alpha + beta) / mu
    return alpha * np.maximum(-t, 0) + beta * np.maximum(t, 0) + Ku * En + Ku * (N - 1) * np.asarray(p) / 2.0


def online_optimum(N: int, beta: float, mu: float) -> float:
    """Kosten der Planerin, die die Besucher einzeln losschickt, sobald der Engpass frei wird (jeder wartet 0, Bedienbeginn des i-ten im Mittel (i−1)/μ): β·N(N−1)/(2μ)."""
    return beta * N * (N - 1) / (2.0 * mu)


def fahrplan_kosten(luecken, N: int, alpha: float, beta: float, mu: float) -> float:
    """Gesamtkosten eines festen Fahrplans: der erste Besucher kommt bei 0, die weiteren nach den Lücken (vorab festgelegt, ohne Kenntnis der Bedienzeiten)."""
    dist = np.array([1.0])
    a = 0.0
    tot = 0.0
    for i in range(N):
        if i > 0:
            g = max(float(luecken[i - 1]), 0.0)
            a += g
            if g > 0:
                dist = dist @ sterbe_kern(len(dist) - 1, mu, g)
        En = float((dist * np.arange(len(dist))).sum())
        tot += alpha * En / mu + beta * (a + En / mu)
        nd = np.zeros(len(dist) + 1)
        nd[1:] = dist
        dist = nd
    return tot


def bester_fahrplan(N: int, alpha: float, beta: float, mu: float):
    """Bester fester Fahrplan (numerisch, L-BFGS-B aus mehreren festen Startpunkten). Rückgabe (Kosten, Lücken); „bester“ gilt für die gefundenen Minima, nicht bewiesen."""
    from scipy.optimize import minimize

    best = None
    for start in (0.5, 1.0, 1.5):
        g0 = np.full(N - 1, start / mu)
        r = minimize(lambda g: fahrplan_kosten(g, N, alpha, beta, mu), g0, method="L-BFGS-B", bounds=[(0, 6.0 / mu)] * (N - 1))
        if best is None or r.fun < best.fun:
            best = r
    return float(best.fun), best.x


def simulation(p, N: int, alpha: float, beta: float, mu: float, t0: float, dt: float, laeufe: int, seed: int, erzwungen: int | None = None):
    """Ereignissimulation (unabhängig von der Vorwärtsrechnung): Rasterpunkte aus p, Gleichstand zufällig, exponentielle Bedienzeiten, Zufalls-Seed fest.
    erzwungen: Rasterpunkt für Besucher 0 (sonst Mittel aller N). Rückgabe (Mittel der Kosten, Standardfehler)."""
    K = len(p)
    tt = t0 + np.arange(K) * dt
    u = R.gleich(R.schluessel(seed, 1), laeufe * N).reshape(laeufe, N)
    tie = R.gleich(R.schluessel(seed, 2), laeufe * N).reshape(laeufe, N)
    svc = R.exponential(R.schluessel(seed, 3), laeufe * N).reshape(laeufe, N) / mu
    cum = np.cumsum(np.asarray(p) / np.sum(p))
    idx = np.minimum(np.searchsorted(cum, u, side="right"), K - 1)
    if erzwungen is not None:
        idx[:, 0] = erzwungen
    ank = tt[idx]
    ordnung = np.argsort(idx + tie, axis=1, kind="stable")
    a_s = np.take_along_axis(ank, ordnung, axis=1)
    frei = np.zeros(laeufe)
    kosten = np.empty((laeufe, N))
    for i in range(N):
        start = np.maximum(np.maximum(a_s[:, i], 0.0), frei)
        frei = start + svc[:, i]
        kosten[np.arange(laeufe), ordnung[:, i]] = alpha * (start - a_s[:, i]) + beta * start
    je_lauf = kosten[:, 0] if erzwungen is not None else kosten.mean(axis=1)
    return float(je_lauf.mean()), float(je_lauf.std(ddof=1) / np.sqrt(laeufe))
