"""Eingriffe im Fluidmodell: Maut (fein, in Stufen gemittelt, einstufig) und Zeitfenster-Tickets. Rechenkern ist `akz_fluid`; hier stehen die Maut-Profile und der Ticket-Ablauf.

Alle Größen sind Modellannahmen. „Anteil am Gewinn“ meint (Gesamtzeitkosten ohne Eingriff − Gesamtzeitkosten mit Eingriff) / (Gesamtzeitkosten ohne Eingriff − Optimum ohne Schlange),
die beiden Werte ohne Eingriff und Optimum aus den geschlossenen Formeln (`akz_formeln`)."""

from dataclasses import dataclass

import numpy as np

import akz_fluid as F
import akz_formeln as FM


@dataclass(frozen=True)
class Fall:
    """Ein Vorstellungs-Fall (Einlass offen): Besucherzahl, Kapazität, Kostensätze, Wunschzeit."""
    N: float
    s: float
    alpha: float
    beta: float
    gamma: float
    tstar: float = 0.0

    @property
    def typ(self):
        return (self.alpha, self.beta, self.gamma)

    @property
    def formel(self):
        return FM.vorstellung(self.N, self.s, self.alpha, self.beta, self.gamma, self.tstar)


def fall_raster(f: Fall, dt: float | None = None, rand=0.5) -> F.Raster:
    """Raster, das den Block der Formel mit Rand enthält (dt Standard: Blocklänge/600, für N = 60, s = 1 also 0,1)."""
    v = f.formel
    laenge = float(v.t_ende - v.t_start)
    dt = laenge / 600.0 if dt is None else dt
    dt = float(np.round(dt, 4))
    return F.raster(float(v.t_start) - rand * laenge, float(v.t_ende) + rand * laenge, dt)


def maut_fein(f: Fall, ras: F.Raster) -> np.ndarray:
    """τ(t) = max(0, δN/s − Abweichungskosten(t)) in Fachmitte."""
    v = f.formel
    t = ras.mitte
    return np.maximum(float(v.kosten) - (f.beta * np.maximum(f.tstar - t, 0.0) + f.gamma * np.maximum(t - f.tstar, 0.0)), 0.0)


def maut_stufen(fein: np.ndarray, ras: F.Raster, breite: float, anker: float, versatz: float = 0.0) -> np.ndarray:
    """Die feine Maut, über Stufen der Breite `breite` gemittelt. Die Stufengrenzen liegen bei anker + versatz·breite + j·breite (anker = Beginn des Blocks)."""
    nb = max(1, int(round(breite / ras.dt)))
    idx0 = int(round((anker - ras.t0) / ras.dt)) + int(round(versatz * nb))
    start = idx0 % nb - nb
    out = np.zeros(ras.K)
    for a0 in range(start, ras.K, nb):
        lo, hi = max(a0, 0), min(a0 + nb, ras.K)
        if hi > lo:
            out[lo:hi] = fein[lo:hi].mean()
    return out


def maut_einstufig(ras: F.Raster, hoehe: float, beginn: float, breite: float) -> np.ndarray:
    """Eine Stufe: Maut `hoehe` für Ankunft in [beginn, beginn + breite), sonst 0."""
    t = ras.mitte
    return np.where((t >= beginn) & (t < beginn + breite), hoehe, 0.0)


@dataclass(frozen=True)
class Ergebnis:
    x: np.ndarray
    c: float
    zeitkosten: float
    einnahmen: float
    wartezeit_max: float
    anteil: float            # Anteil am möglichen Gewinn (siehe Kopf)
    abweichung: float        # Abweichungstest (andere Kostenfunktion)


def bewerte(f: Fall, ras: F.Raster, x, c, toll=None) -> Ergebnis:
    v = f.formel
    tot, _, _ = F.zeitkosten_gesamt(x, [f.typ], ras, f.s, F.OFFEN, f.tstar)
    rev = 0.0 if toll is None else float((x * toll).sum())
    gewinn = float(v.gesamt) - tot
    anteil = gewinn / (float(v.gesamt) - float(v.optimum))
    return Ergebnis(x, float(c), tot, rev, F.groesste_wartezeit(x, ras, f.s, F.OFFEN),
                    anteil, F.abweichung(x, (c,), [f.typ], ras, f.s, F.OFFEN, f.tstar, toll))


def gleichgewicht(f: Fall, ras: F.Raster, toll=None) -> Ergebnis:
    """Gleichgewicht der Vorstellung (ohne oder mit Maut-Profil)."""
    x, c, _ = F.gleichgewicht_1(f.typ, f.N, ras, f.s, F.OFFEN, f.tstar, toll)
    return bewerte(f, ras, x, c, toll)


def tickets(f: Fall, ras: F.Raster, breite: float) -> Ergebnis:
    """Zeitfenster-Tickets der Breite `breite`: Fenster mit Kapazität s·Breite folgen einander ab dem Beginn des Blocks (auf das Raster gerundet); wer ein Ticket hat, kommt nur in
    seinem Fenster, das Gleichgewicht wird Fenster für Fenster gerechnet (die Restschlange eines Fensters geht in das nächste). Das letzte Fenster hat den Rest der Masse."""
    v = f.formel
    nb = max(1, int(round(breite / ras.dt)))
    j = int(round((float(v.t_start) - ras.t0) / ras.dt))
    rest = float(f.N)
    q = 0.0
    x_all = np.zeros(ras.K)
    c_hi = 10.0 * (f.alpha + f.beta + f.gamma) * ras.K * ras.dt
    while rest > 1e-9 and j < ras.K:
        hi = min(j + nb, ras.K)
        m = min(f.s * nb * ras.dt, rest)
        sub = F.Raster(ras.t0 + j * ras.dt, ras.dt, hi - j)
        xw, c, q = F.gleichgewicht_1(f.typ, m, sub, f.s, F.OFFEN, f.tstar, None, None, q, c_hi)
        x_all[j:hi] = xw
        rest -= m
        j = hi
    if rest > 1e-6:
        raise ValueError("Das Raster reicht für die Fenster nicht aus.")
    tot, _, _ = F.zeitkosten_gesamt(x_all, [f.typ], ras, f.s, F.OFFEN, f.tstar)
    gewinn = float(v.gesamt) - tot
    return Ergebnis(x_all, float("nan"), tot, 0.0, F.groesste_wartezeit(x_all, ras, f.s, F.OFFEN),
                    gewinn / (float(v.gesamt) - float(v.optimum)), 0.0)


def beste_einstufige(f: Fall, ras: F.Raster, breiten, hoehen, beginne) -> tuple:
    """Beste einstufige Maut auf einem Parameterraster (Mindestwert für „beste“: das Raster ist grob). Rückgabe (Ergebnis, (hoehe, beginn, breite), Zahl der gerechneten Gleichgewichte)."""
    best, par, n = None, None, 0
    for w in breiten:
        for h in hoehen:
            for a in beginne:
                n += 1
                e = gleichgewicht(f, ras, maut_einstufig(ras, h, a, w))
                if abs(e.x.sum() - f.N) > 0.005 * f.N:
                    continue
                if best is None or e.zeitkosten < best.zeitkosten:
                    best, par = e, (h, a, w)
    return best, par, n
