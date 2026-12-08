"""Zwei Besuchertypen mit verschiedenen Kostensätzen im Fluidmodell (Einlass offen, gemeinsame Wunschzeit): Gleichgewicht ohne Maut, Systemoptimum, Maut aus den Dualwerten
des Transportproblems, Wer gewinnt und wer verliert, zufällige Instanzen (SplitMix64, Zufalls-Seed).

Alle Zahlen sind Modellannahmen. Der Löser (`akz_fluid.gleichgewicht_2`) kann scheitern: er meldet dann `None`, und die Instanz wird nicht ausgewertet, sondern gezählt (die
Auswahl der gelösten Instanzen ist nicht untersucht, siehe README)."""

from dataclasses import dataclass

import numpy as np

import akz_fluid as F
import akz_rng as R

N_GESAMT = 60.0
KAPAZITAET = 1.0
DT = 0.25
TOLERANZ_PRUEFUNG = 0.02        # größter relativer Abstand der Kosten benutzter Fächer vom billigsten Fach
TOLERANZ_VERLUST = 0.01         # „verliert“ nur bei mehr als 1 % Mehrkosten (Rasterfehler)


@dataclass(frozen=True)
class Typen:
    """Zwei Typen: Anteil des ersten Typs und die Kostensätze (α, β, γ) beider."""
    anteil: float
    t1: tuple
    t2: tuple
    N: float = N_GESAMT
    s: float = KAPAZITAET

    @property
    def types(self):
        return [self.t1, self.t2]

    @property
    def massen(self):
        return (self.anteil * self.N, (1 - self.anteil) * self.N)


def zufaellige_instanz(seed: int, nr: int) -> Typen:
    """Instanz Nr. `nr` zum Zufalls-Seed: Anteil Typ 1 ~ U(0,2; 0,8), α₁ ~ U(1; 3), α₂ = α₁·LogU(0,4; 2,5), β = α·U(0,2; 0,8), γ = α·U(0,8; 3). Modellannahmen."""
    u = R.gleich(R.schluessel(seed, nr, 7), 7)
    f = 0.2 + 0.6 * u[0]
    a1 = 1.0 + 2.0 * u[1]
    a2 = a1 * float(np.exp(np.log(0.4) + (np.log(2.5) - np.log(0.4)) * u[2]))
    t1 = (a1, a1 * (0.2 + 0.6 * u[3]), a1 * (0.8 + 2.2 * u[4]))
    t2 = (a2, a2 * (0.2 + 0.6 * u[5]), a2 * (0.8 + 2.2 * u[6]))
    return Typen(f, t1, t2)


def raster_fuer(tp: Typen, dt=None) -> F.Raster:
    laenge = tp.N / tp.s
    dt = laenge / 240.0 if dt is None else dt
    return F.raster(-1.0 * laenge, 0.6 * laenge, float(np.round(dt, 4)))


@dataclass(frozen=True)
class Auswertung:
    """Ergebnis einer gelösten Instanz (Zahlen je Kopf, Gesamtkosten ohne Maut)."""
    poa: float                   # Zeitkosten im Gleichgewicht / Zeitkosten des Optimums ohne Schlange (gleiche Massen)
    gewinn: float                # Anteil der vermiedenen Zeitkosten an den Zeitkosten im Gleichgewicht
    kosten_ohne: tuple           # Zeitkosten je Kopf je Typ im Gleichgewicht
    kosten_maut: tuple           # Zeitkosten plus Maut je Kopf je Typ im Optimum mit Maut
    rueckzahlung: float          # Einnahmen / Gesamtzahl der Besucher
    verlierer_ohne: tuple        # Wahrheitswerte je Typ: zahlt mit Maut (Zeit plus Maut) mehr als ohne
    verlierer_mit: tuple         # dasselbe nach gleicher Rückzahlung je Kopf
    abstand_mit: tuple           # (Kosten ohne − (Kosten mit Maut − Rückzahlung)) / Kosten ohne, je Typ: positiv = der Typ gewinnt
    einnahmen: float
    pruefung_gg: float
    pruefung_maut: float
    typ_mit_gg: object           # das Gleichgewicht (für Abbildungen)
    optimum: object              # (X, Preise)


def loese(tp: Typen, ras: F.Raster | None = None):
    """Wertet eine Instanz aus; None, wenn der Löser die Typmassen nicht trifft oder der Abweichungstest nicht besteht."""
    ras = raster_fuer(tp) if ras is None else ras
    types, massen, s = tp.types, tp.massen, tp.s
    g = F.gleichgewicht_2(types, massen, ras, s, F.OFFEN, 0.0)
    if g is None or g.pruefung > TOLERANZ_PRUEFUNG:
        return None
    x = g.x
    xg = x.sum(axis=0)
    ist = [float(x[i].sum()) for i in range(2)]
    c_ohne = []
    for i, typ in enumerate(types):
        ci, _, _ = F.kosten_je_fach(xg, typ, ras, s, F.OFFEN, 0.0)
        c_ohne.append(float((x[i] * ci).sum() / ist[i]))
    tc_eq = sum(c_ohne[i] * ist[i] for i in range(2))
    tc_opt, X, preis = F.optimum_lp(types, ist, ras, s, F.OFFEN, 0.0)
    xo = X.sum(axis=0)
    pr_m = F.abweichung(X, (0, 0), types, ras, s, F.OFFEN, 0.0, preis)
    if pr_m > TOLERANZ_PRUEFUNG:
        return None
    c_maut = []
    for i, typ in enumerate(types):
        ci, _, _ = F.kosten_je_fach(xo, typ, ras, s, F.OFFEN, 0.0, preis)
        c_maut.append(float((X[i] * ci).sum() / ist[i]))
    einn = float((xo * preis).sum())
    rueck = einn / sum(ist)
    ver_o = tuple(bool(c_maut[i] > c_ohne[i] * (1 + TOLERANZ_VERLUST)) for i in range(2))
    ver_m = tuple(bool(c_maut[i] - rueck > c_ohne[i] * (1 + TOLERANZ_VERLUST)) for i in range(2))
    abst = tuple((c_ohne[i] - (c_maut[i] - rueck)) / c_ohne[i] for i in range(2))
    return Auswertung(tc_eq / tc_opt, (tc_eq - tc_opt) / tc_eq, tuple(c_ohne), tuple(c_maut), rueck, ver_o, ver_m, abst, einn, g.pruefung, pr_m, g, (X, preis))
