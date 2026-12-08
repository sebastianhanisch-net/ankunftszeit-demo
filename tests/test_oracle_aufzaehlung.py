"""Orakel 2: das atomare Spiel gegen eine frisch geschriebene Vollaufzählung in Brüchen. Die Demo rechnet die Reihenfolge im Slot mit Gruppenstart-Formeln und ganzzahlig skalierten Kosten;
das Orakel simuliert jede Reihenfolge aller N! Besucherreihenfolgen einzeln (stabile Ordnung nach Ankunftsslot, Gleichstand nach der Permutation) und mittelt in Brüchen."""

import itertools
from fractions import Fraction as Fr
from math import factorial

import pytest

import akz_atomar as A


def _kosten_je_slot(belegung, t0, t_open, tstar, alpha, beta, gamma, maut):
    """Erwartete Kosten eines Besuchers je Ankunftsslot (nur besetzte Slots): Mittel über alle Permutationen der Besucher als Prioritätsreihenfolge."""
    besucher = [t0 + i for i, c in enumerate(belegung) for _ in range(c)]
    n = len(besucher)
    summe = {}
    for perm in itertools.permutations(range(n)):
        # Reihenfolge der Abfertigung: nach Ankunftsslot, innerhalb eines Slots nach Rang in der Permutation
        ordnung = sorted(range(n), key=lambda b: (besucher[b], perm[b]))
        frei = t_open
        for b in ordnung:
            d = max(frei, besucher[b])
            frei = d + 1
            k = alpha * (d - besucher[b]) + beta * max(tstar - d, 0) + gamma * max(d - tstar, 0) + maut(besucher[b])
            summe.setdefault(besucher[b], []).append(k)
    return {a: Fr(sum(v), len(v)) for a, v in summe.items()}


def _kosten_im_slot(belegung, t0, t_open, tstar, alpha, beta, gamma, maut):
    """Mittel der Kosten je Besucher im Slot (jede der N! Permutationen gleich wahrscheinlich, jeder Besucher im Slot gleich oft an jeder Stelle)."""
    return _kosten_je_slot(belegung, t0, t_open, tstar, alpha, beta, gamma, maut)


def _anzahl_gleichgewichte(N, modus, alpha, beta, gamma, mit_maut=False, tstar=0):
    t0, S, t_open = A.fenster(N, modus)
    maut = lambda a: 0  # noqa: E731
    if mit_maut:
        blk, _ = A.optimalblock(N, t0, S, tstar, beta, gamma)
        k = max(A.abweichung(blk + i, tstar, beta, gamma) for i in range(N))
        maut = lambda a: max(0, k - A.abweichung(a, tstar, beta, gamma))  # noqa: E731
    cache = {}

    def kosten(b):
        key = tuple(b)
        if key not in cache:
            cache[key] = _kosten_im_slot(b, t0, t_open, tstar, alpha, beta, gamma, maut)
        return cache[key]

    anzahl = 0
    for b in A.profile(N, S):
        ck = kosten(b)
        ok = True
        for i, c in enumerate(b):
            if not c:
                continue
            jetzt = ck[t0 + i]
            for j in range(S):
                if j == i:
                    continue
                b2 = list(b)
                b2[i] -= 1
                b2[j] += 1
                if kosten(b2)[t0 + j] < jetzt:
                    ok = False
                    break
            if not ok:
                break
        anzahl += ok
    return anzahl


@pytest.mark.parametrize("satz", [(2, 1, 2), (3, 1, 3), (2, 1, 4), (4, 1, 2)])
def test_n3_vorstellung_anzahl_reiner_gleichgewichte_gleicht_der_aufzaehlung(satz):
    orakel = _anzahl_gleichgewichte(3, "vorstellung", *satz)
    assert orakel == A.untersuche(3, "vorstellung", *satz)["n_gg"]
    assert (orakel == 1) == (satz == (3, 1, 3))                       # nur bei α = γ = 3, β = 1 trifft der Block genau auf Gleichstand


@pytest.mark.parametrize("satz", [(2, 1, 2), (3, 1, 3)])
def test_n4_vorstellung_gleicht_der_aufzaehlung(satz):
    assert _anzahl_gleichgewichte(4, "vorstellung", *satz) == A.untersuche(4, "vorstellung", *satz)["n_gg"]


def test_n3_oeffnung_gleicht_der_aufzaehlung():
    assert _anzahl_gleichgewichte(3, "oeffnung", 2, 1, 1) == A.untersuche(3, "oeffnung", 2, 1, 1)["n_gg"]


@pytest.mark.parametrize("satz", [(2, 1, 2), (3, 1, 3)])
def test_n3_mit_maut_gleicht_der_aufzaehlung_und_der_block_ist_dabei(satz):
    assert _anzahl_gleichgewichte(3, "vorstellung", *satz, mit_maut=True) == A.untersuche(3, "vorstellung", *satz, mit_maut=True)["n_gg"] >= 1
    assert A.untersuche(3, "vorstellung", *satz, mit_maut=True)["optimalblock_dabei"] is True


def test_die_gefrorene_tabelle_gleicht_einer_neuen_aufzaehlung_fuer_n_bis_4():
    import akz_frozen as Fz

    for z in Fz.atomar()["zeilen"]:
        if z["N"] <= 4:
            neu = A.untersuche(z["N"], z["modus"], z["alpha"], z["beta"], z["gamma"], mit_maut=z["maut"])
            assert neu == z


def test_profilzahlen_sind_mehrfachmengen():
    t0, S, _ = A.fenster(4, "vorstellung")
    assert sum(1 for _ in A.profile(4, S)) == 495 == len(list(itertools.combinations_with_replacement(range(S), 4)))
    assert factorial(3) == 6
