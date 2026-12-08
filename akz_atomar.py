"""Atomares Engpassspiel mit ganzzahligen Zeitfenstern („Slots“), Vollaufzählung aller reinen Gleichgewichte in exakter Ganzzahlrechnung (Modell D).

N gleiche Besucher, ein Engpass, der je Slot genau einen Besucher abfertigt, Abfertigung in der Reihenfolge der Ankunftsslots; kommen mehrere im selben Slot an, ist ihre Reihenfolge
zufällig (jede Stellung gleich wahrscheinlich), die Kosten sind der Mittelwert über die Stellungen. Kosten eines Besuchers, der im Slot a ankommt und im Slot d abgefertigt wird:
α·(d − a) + β·max(t* − d, 0) + γ·max(d − t*, 0) + Maut(a). Ein reines Gleichgewicht ist eine Belegung der Slots (eine Zahl Besucher je Slot), in der kein einzelner Besucher durch Wechsel
in einen anderen Slot gewinnt (Gleichstand zählt als Gleichgewicht). Alle Kostensätze sind ganze Zahlen; die Kosten werden mit kgV(1..N) multipliziert und damit ganzzahlig verglichen.

Das Modell dient der Prüfung und einem Absatz der App; die Besucher in der App sind eine Masse (`akz_fluid`)."""

import itertools
from fractions import Fraction
from math import lcm

NEG = -10**6


def abweichung(d, tstar, beta, gamma):
    return beta * max(tstar - d, 0) + gamma * max(d - tstar, 0)


def gruppenstart(belegung, t0, i, t_open):
    """Slot, in dem die Gruppe im Slot-Index i mit der Abfertigung beginnt (Slot für Slot nacheinander abgefertigt)."""
    frei = t_open
    for k, c in enumerate(belegung):
        if c == 0:
            continue
        start = max(frei, t0 + k)
        if k == i:
            return start
        frei = start + c
    raise ValueError("leerer Slot")


def kosten_skaliert(belegung, t0, i, t_open, tstar, alpha, beta, gamma, maut, L):
    """L × (erwartete Kosten eines Besuchers im Slot-Index i): ganzzahlig, wenn alle Kostensätze und die Maut ganzzahlig sind und L durch jede Gruppengröße teilbar ist."""
    g = belegung[i]
    a = t0 + i
    s0 = gruppenstart(belegung, t0, i, t_open)
    summe = 0
    for u in range(g):
        d = s0 + u
        summe += alpha * (d - a) + abweichung(d, tstar, beta, gamma)
    return (L // g) * summe + L * maut(a)


def gesamtkosten_skaliert(belegung, t0, t_open, tstar, alpha, beta, gamma, L):
    """L × Gesamtkosten (ohne Maut) der Belegung."""
    tot = 0
    for i, c in enumerate(belegung):
        if c:
            tot += c * kosten_skaliert(belegung, t0, i, t_open, tstar, alpha, beta, gamma, lambda a: 0, L)
    return tot


def profile(N, S):
    """Alle Belegungen von S Slots mit N gleichen Besuchern (Mehrfachmengen)."""
    for combo in itertools.combinations_with_replacement(range(S), N):
        belegung = [0] * S
        for x in combo:
            belegung[x] += 1
        yield belegung


def ist_gleichgewicht(belegung, t0, t_open, tstar, alpha, beta, gamma, maut, L):
    S = len(belegung)
    for i in range(S):
        if belegung[i] == 0:
            continue
        aktuell = kosten_skaliert(belegung, t0, i, t_open, tstar, alpha, beta, gamma, maut, L)
        for j in range(S):
            if j == i:
                continue
            b2 = belegung[:]
            b2[i] -= 1
            b2[j] += 1
            if kosten_skaliert(b2, t0, j, t_open, tstar, alpha, beta, gamma, maut, L) < aktuell:
                return False
    return True


def fenster(N, modus):
    """(t0, S, t_open) des Aufzählungsfensters: Vorstellung [−N, N], Öffnung [−2N, N]."""
    if modus == "vorstellung":
        return -N, 2 * N + 1, NEG
    return -2 * N, 3 * N + 1, 0


def optimalblock(N, t0, S, tstar, beta, gamma):
    """Zusammenhängender Block von N Slots ohne Schlange mit den kleinsten Abweichungskosten (erster Slot, Kosten); der Block ist das Optimum ohne Schlange, weil jeder Slot nur einen
    Besucher aufnimmt und α keine Rolle spielt (Vorstellung)."""
    best = None
    for st in range(t0, t0 + S - N + 1):
        tot = sum(abweichung(st + i, tstar, beta, gamma) for i in range(N))
        if best is None or tot < best[0]:
            best = (tot, st)
    return best[1], best[0]


def untersuche(N, modus, alpha, beta, gamma, mit_maut=False, tstar=0):
    """Vollaufzählung einer Instanz. Rückgabe ein Wörterbuch (nur Ganzzahlen, Brüche als Text und Wahrheitswerte) für die gefrorene Tabelle."""
    t0, S, t_open = fenster(N, modus)
    L = lcm(*range(1, N + 1))
    maut = lambda a: 0  # noqa: E731
    k_niveau = None
    if mit_maut:
        blk, _ = optimalblock(N, t0, S, tstar, beta, gamma)
        k_niveau = max(abweichung(blk + i, tstar, beta, gamma) for i in range(N))
        maut = lambda a: max(0, k_niveau - abweichung(a, tstar, beta, gamma))  # noqa: E731
    bestes = None
    gg = []
    n_prof = 0
    for b in profile(N, S):
        n_prof += 1
        tc = gesamtkosten_skaliert(b, t0, t_open, tstar, alpha, beta, gamma, L)
        if bestes is None or tc < bestes:
            bestes = tc
        if ist_gleichgewicht(b, t0, t_open, tstar, alpha, beta, gamma, maut, L):
            gg.append((tc, b))
    out = {
        "N": N, "modus": modus, "alpha": alpha, "beta": beta, "gamma": gamma, "maut": mit_maut,
        "profile": n_prof, "optimum": str(Fraction(bestes, L)), "n_gg": len(gg),
        "schlangenfrei": (all(max(b) == 1 for _, b in gg) if gg else None),
    }
    if gg:
        out["poa_schlechtestes"] = str(Fraction(max(tc for tc, _ in gg), bestes))
        out["poa_bestes"] = str(Fraction(min(tc for tc, _ in gg), bestes))
        blk_slots = None
        if mit_maut:
            blk, _ = optimalblock(N, t0, S, tstar, beta, gamma)
            blk_slots = [0] * S
            for i in range(N):
                blk_slots[blk + i - t0] = 1
            out["optimalblock_dabei"] = any(b == blk_slots for _, b in gg)
    return out


# Die Instanzen der gefrorenen Tabelle: (N, Modus, α, β, γ). 17 Vorstellungen, 6 Öffnungen; mit Maut die 16 Vorstellungen mit N = 3 bis 6.
KOSTENSAETZE_V = ((2, 1, 2), (3, 1, 3), (2, 1, 4), (4, 1, 2))
INSTANZEN = ([(N, "vorstellung", *k) for k in KOSTENSAETZE_V for N in (3, 4, 5, 6)] + [(7, "vorstellung", 2, 1, 2)]
             + [(N, "oeffnung", *k) for k in ((2, 1, 1), (1, 1, 1)) for N in (3, 4, 5)])
INSTANZEN_MAUT = [(N, "vorstellung", *k) for k in KOSTENSAETZE_V for N in (3, 4, 5, 6)]
