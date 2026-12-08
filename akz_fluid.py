"""Fluidmodell auf einem Zeitraster: Gleichgewicht der Ankunftszeiten (ein oder zwei Besuchertypen), Maut, Zeitfenster-Tickets, Systemoptimum.

Besucher sind eine Masse; ein Engpass mit Kapazität s, Abfertigung in der Reihenfolge des Eintreffens; Kosten eines Besuchers, der bei t eintrifft und zur Zeit d abgefertigt wird:
α·(d − t) + β·max(t* − d, 0) + γ·max(d − t*, 0) + Maut(t). Ankunftszeiten liegen in Rasterfächern der Breite dt; **alle Besucher eines Fachs sind eine Masse in zufälliger
Reihenfolge**, ihre Kosten sind die bei der mittleren Schlangenlänge im Fach (Annahme dieser Demo; mit dieser Annahme hängen die Ergebnisse zu Zeitfenstern an, siehe README).

Gleichgewicht (Vorwärtsrechnung): Die Kosten eines Fachs hängen nur von früheren Fächern und dem Fach selbst ab. Bei Kostenniveau c ist die Schlange in einem benutzten Fach genau so lang,
dass die Kosten c betragen („Bedarf“); der Zufluss ist so groß, dass die mittlere Schlange im Fach den Bedarf erreicht. Das Niveau c wird durch Bisektion so gewählt, dass die
Gesamtmasse stimmt. Bei zwei Typen bestimmt der Typ mit dem größeren Bedarf das Fach (bei Gleichstand wird das Fach geteilt, damit die Masse je Typ stetig in c ist), die Niveaus
c₁, c₂ werden verschachtelt per Bisektion gefunden."""

from dataclasses import dataclass

import numpy as np

OFFEN = -1e18          # Tor immer offen (Vorstellung)
SCHLAFEN = 1e-9


@dataclass(frozen=True)
class Raster:
    t0: float
    dt: float
    K: int

    @property
    def anfang(self):
        return self.t0 + self.dt * np.arange(self.K)

    @property
    def mitte(self):
        return self.t0 + self.dt * (np.arange(self.K) + 0.5)


def raster(t_von: float, t_bis: float, dt: float) -> Raster:
    """Raster, dessen Grenzen Vielfache von dt sind (dann liegen Öffnung und Fenstergrenzen auf Rastergrenzen)."""
    t0 = dt * np.floor(t_von / dt)
    K = int(np.ceil((t_bis - t0) / dt - 1e-9))
    return Raster(float(t0), float(dt), K)


def bedienung(ras: Raster, s: float, t_open: float) -> np.ndarray:
    """Abgefertigte Masse je Fach: s·dt, sobald das Fach nach der Öffnung beginnt."""
    return np.where(ras.anfang >= t_open - 1e-9, s * ras.dt, 0.0)


def abfertigungszeit(t, q, s, t_open):
    """Zeitpunkt der Abfertigung eines Besuchers, der bei t eintrifft und q Masse vor sich hat."""
    return np.maximum(t, t_open) + q / s


def kosten_zeit(t, d, typ, tstar):
    """Zeitkosten ohne Maut: α·(d − t) + β·max(t* − d, 0) + γ·max(d − t*, 0)."""
    a, b, g = typ
    return a * (d - t) + b * np.maximum(tstar - d, 0.0) + g * np.maximum(d - tstar, 0.0)


def _bedarf(c, typ, ras: Raster, s, t_open, tstar, toll, erlaubt):
    """Schlangenlänge (Masse) in der Fachmitte, bei der ein Besucher des Typs genau die Kosten c hat; nan = Besucher des Typs kommen hier bei Kosten c nicht (Zeit zu früh oder zu spät)."""
    a, b, g = typ
    t = ras.mitte
    d0 = np.maximum(t, t_open)
    f0 = kosten_zeit(t, d0, typ, tstar) + toll
    wunsch = f0 < c
    if erlaubt is not None:
        wunsch = wunsch & erlaubt
    ce = c - toll
    d1 = (ce + a * t - b * tstar) / (a - b) if a != b else np.full_like(t, np.inf)
    d2 = (ce + a * t + g * tstar) / (a + g)
    D = np.where(d1 <= tstar, d1, d2)
    return np.where(wunsch, np.maximum(s * (D - d0), 0.0), np.nan)


def _zufluss(Q, serve, q0=0.0):
    """Zufluss je Fach, so dass die mittlere Schlange im Fach den Bedarf Q erreicht (x = 2(Q − q) + Bedienung); Rückgabe (x, Schlange am Ende)."""
    K = len(Q)
    x = np.zeros(K)
    q = q0
    Ql = Q.tolist()
    sl = serve.tolist()
    xs = x.tolist()
    for k in range(K):
        Qk = Ql[k]
        if Qk == Qk:                       # kein nan
            v = 2.0 * (Qk - q) + sl[k]
            if v > 0.0:
                xs[k] = v
                q += v - sl[k]
            else:
                q -= sl[k]
        else:
            q -= sl[k]
        if q < 0.0:
            q = 0.0
    return np.array(xs), q


def masse(c, typ, ras, s, t_open, tstar, toll, erlaubt=None, q0=0.0):
    serve = bedienung(ras, s, t_open)
    Q = _bedarf(c, typ, ras, s, t_open, tstar, toll, erlaubt)
    x, qe = _zufluss(Q, serve, q0)
    return x, qe


@dataclass(frozen=True)
class Gleichgewicht:
    x: np.ndarray            # (M, K) Masse je Typ und Fach
    c: tuple                 # Kostenniveaus je Typ (Zeit plus Maut)
    ras: Raster
    gesamt_masse: float
    pruefung: float          # größte relative Abweichung der Kosten benutzter Fächer vom Niveau (Abweichungstest, andere Kostenfunktion)


def schlange_aus_zufluss(x_gesamt, ras: Raster, s, t_open, q0=0.0):
    """Schlange (Masse) am Anfang jedes Fachs und mittlere Schlange im Fach, aus dem Gesamtzufluss (Lindley-Rekursion, unabhängig von der Bedarfsrechnung)."""
    serve = bedienung(ras, s, t_open)
    K = ras.K
    q = np.empty(K + 1)
    qm = np.empty(K)
    q[0] = q0
    for k in range(K):
        delta = x_gesamt[k] - serve[k]
        qm[k] = max(q[k] + 0.5 * delta, 0.0)
        q[k + 1] = max(q[k] + delta, 0.0)
    return q, qm


def kosten_je_fach(x_gesamt, typ, ras: Raster, s, t_open, tstar, toll=None):
    """Kosten (Zeit plus Maut) eines Besuchers des Typs in jedem Fach, wenn der Gesamtzufluss x_gesamt ist; dazu Abfertigungszeit und Wartezeit. Unabhängig von der Gleichgewichtsrechnung."""
    q, qm = schlange_aus_zufluss(x_gesamt, ras, s, t_open)
    t = ras.mitte
    d = abfertigungszeit(t, qm, s, t_open)
    c = kosten_zeit(t, d, typ, tstar)
    if toll is not None:
        c = c + toll
    return c, d, d - t


def zeitkosten_gesamt(x, types, ras, s, t_open, tstar):
    """Summe der Zeitkosten (ohne Maut) über alle Typen; x: (M, K) oder (K,) bei einem Typ. Rückgabe (Summe, Kosten je Typ je Fach (M, K), Wartezeit je Fach)."""
    x = np.atleast_2d(x)
    xg = x.sum(axis=0)
    tot = 0.0
    cs = []
    for i, typ in enumerate(types):
        c, d, w = kosten_je_fach(xg, typ, ras, s, t_open, tstar)
        cs.append(c)
        tot += float((x[i] * c).sum())
    return tot, np.array(cs), w


def groesste_wartezeit(x_gesamt, ras, s, t_open, schwelle=1e-6):
    q, qm = schlange_aus_zufluss(x_gesamt, ras, s, t_open)
    t = ras.mitte
    w = abfertigungszeit(t, qm, s, t_open) - t
    benutzt = x_gesamt > schwelle * max(x_gesamt.sum(), 1e-12) / len(x_gesamt)
    return float(w[benutzt].max()) if benutzt.any() else 0.0


def abweichung(x, c, types, ras, s, t_open, tstar, toll=None):
    """Abweichungstest: größte relative Abstand der Kosten benutzter Fächer vom billigsten Fach des Typs (0 = Gleichgewicht). Benutzt = mehr als 0,1 % des Fachanteils."""
    x = np.atleast_2d(x)
    xg = x.sum(axis=0)
    schlimm = 0.0
    for i, typ in enumerate(types):
        m = x[i].sum()
        if m <= 0:
            continue
        ci, _, _ = kosten_je_fach(xg, typ, ras, s, t_open, tstar, toll)
        benutzt = x[i] > 1e-3 * m / ras.K
        if not benutzt.any():
            continue
        mittel = float((x[i] * ci).sum() / m)
        schlimm = max(schlimm, float((ci[benutzt].max() - ci.min()) / max(mittel, 1e-12)))
    return schlimm


def _bisect(f, lo, hi, n=48):
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return hi          # die Seite, auf der die Masse erreicht ist (bei einem Sprung der Masse in c nie die leere Seite)


def gleichgewicht_1(typ, N, ras: Raster, s, t_open, tstar, toll=None, erlaubt=None, q0=0.0, c_hi=None):
    """Gleichgewicht für gleiche Besucher; Rückgabe (x (K,), c, Schlange am Ende). toll: None oder Array (K,) (Maut je Fach)."""
    toll_a = np.zeros(ras.K) if toll is None else np.asarray(toll, dtype=float)
    if c_hi is None:
        a, b, g = typ
        c_hi = 3.0 * (max(b * g / (b + g), 1e-9) * N / s + max(a, g) * N / s) + 2.0 * float(toll_a.max(initial=0.0)) + 1.0

    def defekt(c):
        x, _ = masse(c, typ, ras, s, t_open, tstar, toll_a, erlaubt, q0)
        return x.sum() - N

    c = _bisect(defekt, 0.0, c_hi)
    x, qe = masse(c, typ, ras, s, t_open, tstar, toll_a, erlaubt, q0)
    return x, c, qe


def gleichgewicht_2(types, masses, ras: Raster, s, t_open, tstar, toll=None, c_hi=None, eps=0.003):
    """Gleichgewicht für zwei Typen. Rückgabe None, wenn die Niveaus (c₁, c₂) die Typmassen nicht treffen (die Aufgabe ist dann im Raster nicht lösbar oder
    die Bisektion findet keinen Vorzeichenwechsel); sonst ein Gleichgewicht mit Abweichungstest."""
    toll_a = np.zeros(ras.K) if toll is None else np.asarray(toll, dtype=float)
    serve = bedienung(ras, s, t_open)
    if c_hi is None:
        c_hi = tuple(1.5 * (b * g / (b + g)) * sum(masses) / s + 2.0 * float(toll_a.max(initial=0.0)) + 1.0 for (a, b, g) in types)

    def teilen(c1, c2):
        Q1 = _bedarf(c1, types[0], ras, s, t_open, tstar, toll_a, None)
        Q2 = _bedarf(c2, types[1], ras, s, t_open, tstar, toll_a, None)
        Q = np.fmax(Q1, Q2)
        f1, f2 = ~np.isnan(Q1), ~np.isnan(Q2)
        w1 = np.where(f1 & ~f2, 1.0, np.where(f2 & ~f1, 0.0, 0.5))
        both = f1 & f2
        h = eps * np.maximum(np.fmax(Q1, Q2), 1.0)
        w1 = np.where(both, np.clip(0.5 + (np.where(both, Q1, 0.0) - np.where(both, Q2, 0.0)) / (2 * h), 0.0, 1.0), w1)
        x, _ = _zufluss(Q, serve)
        return x * w1, x * (1 - w1)

    def innen(c1):
        """c₂ so, dass Typ 2 seine Masse erreicht; None, wenn das bis c_hi nicht gelingt."""
        if teilen(c1, c_hi[1])[1].sum() < masses[1]:
            return None
        c2 = _bisect(lambda c: teilen(c1, c)[1].sum() - masses[1], 0.0, c_hi[1], 40)
        return c2

    lo, hi = 0.0, c_hi[0]
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        c2 = innen(mid)
        if c2 is None or teilen(mid, c2)[0].sum() >= masses[0]:
            hi = mid
        else:
            lo = mid
    c1 = 0.5 * (lo + hi)
    c2 = innen(c1)
    if c2 is None:
        return None
    x1, x2 = teilen(c1, c2)
    x = np.array([x1, x2])
    if abs(x1.sum() - masses[0]) > 0.01 * sum(masses) or abs(x2.sum() - masses[1]) > 0.01 * sum(masses):
        return None
    pr = abweichung(x, (c1, c2), types, ras, s, t_open, tstar, toll_a)
    return Gleichgewicht(x, (c1, c2), ras, float(x.sum()), pr)


def optimum_lp(types, masses, ras: Raster, s, t_open, tstar):
    """Systemoptimum ohne Schlange: Transportproblem (HiGHS): Masse je Typ auf Fächer verteilen, jedes Fach höchstens s·dt, Kosten = Abweichung von der Wunschzeit in Fachmitte.
    Rückgabe (Gesamtkosten, X (M, K), Preise je Fach = Dualwerte der Fachkapazität (≥ 0))."""
    from scipy.optimize import linprog

    M, K = len(types), ras.K
    t = ras.mitte
    kost = np.empty((M, K))
    for i, (a, b, g) in enumerate(types):
        kost[i] = b * np.maximum(tstar - t, 0.0) + g * np.maximum(t - tstar, 0.0)
    cap = bedienung(ras, s, t_open)
    A_eq = np.zeros((M, M * K))
    for i in range(M):
        A_eq[i, i * K:(i + 1) * K] = 1.0
    A_ub = np.zeros((K, M * K))
    for i in range(M):
        A_ub[np.arange(K), i * K + np.arange(K)] = 1.0
    res = linprog(kost.ravel(), A_ub=A_ub, b_ub=cap, A_eq=A_eq, b_eq=np.asarray(masses, dtype=float), bounds=(0, None), method="highs")
    if res.status != 0:
        raise RuntimeError(res.message)
    return float(res.fun), res.x.reshape(M, K), np.maximum(-res.ineqlin.marginals, 0.0)
