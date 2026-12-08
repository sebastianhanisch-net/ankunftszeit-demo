"""Zufall: SplitMix64 gegen eine frisch geschriebene Ganzzahl-Fassung, Ströme je Zweck, Mittel und Streuung der Ziehungen, Zufalls-Seeds der Tabelle und der Simulation."""

import numpy as np
import pytest

import akz_constants as C
import akz_rng as R
import akz_typen as T

MASK = (1 << 64) - 1


def _splitmix(seed, n):
    """Schulbuchfassung von SplitMix64 mit Python-Ganzzahlen (Zustand wächst um die goldene Konstante)."""
    z, aus = seed & MASK, []
    for _ in range(n):
        z = (z + 0x9E3779B97F4A7C15) & MASK
        x = z
        x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & MASK
        aus.append(x ^ (x >> 31))
    return aus


def test_splitmix_gleich_schulbuchfassung_und_bekannter_wert():
    assert _splitmix(0, 1)[0] == 0xE220A8397B1DCDAF                      # bekannter erster Wert zum Startwert 0
    for start in (0, 1, 12345, R.schluessel(7001, 3)):
        assert [int(x) for x in R.u64(start, 50)] == _splitmix(start, 50)


def test_gleichverteilte_zahlen_liegen_in_null_bis_eins_und_haben_53_bit():
    u = R.gleich(99, 100000)
    assert u.min() >= 0.0 and u.max() < 1.0
    assert u.mean() == pytest.approx(0.5, abs=0.005)
    assert u[0] == (_splitmix(99, 1)[0] >> 11) / float(1 << 53)


def test_exponentielle_ziehungen_haben_mittel_und_streuung_eins():
    e = R.exponential(5, 200000)
    assert e.min() >= 0 and e.mean() == pytest.approx(1.0, abs=0.01) and e.std() == pytest.approx(1.0, abs=0.02)


def test_stroeme_sind_je_zweck_unabhaengig_und_reproduzierbar():
    assert np.array_equal(R.gleich(R.schluessel(1, 2), 100), R.gleich(R.schluessel(1, 2), 100))
    assert R.schluessel(1, 2) != R.schluessel(2, 1) and R.schluessel(1, 2) != R.schluessel(1, 3)
    assert not np.array_equal(R.gleich(R.schluessel(7, 1), 50), R.gleich(R.schluessel(7, 2), 50))


def test_zufalls_seeds_der_tabelle_sind_verschieden_und_die_instanzen_reproduzierbar():
    assert T.zufaellige_instanz(20261207, 0) == T.zufaellige_instanz(20261207, 0)
    assert T.zufaellige_instanz(20261207, 0) != T.zufaellige_instanz(20261208, 0) and T.zufaellige_instanz(20261207, 0) != T.zufaellige_instanz(20261207, 1)


def test_instanzen_halten_die_angegebenen_verteilungsgrenzen_ein():
    for nr in range(300):
        tp = T.zufaellige_instanz(20261207, nr)
        assert 0.2 <= tp.anteil <= 0.8
        for a, b, g in (tp.t1, tp.t2):
            assert 0.2 * a <= b <= 0.8 * a and 0.8 * a <= g <= 3.0 * a and b < a
        assert 1.0 <= tp.t1[0] <= 3.0 and 0.4 <= tp.t2[0] / tp.t1[0] <= 2.5 + 1e-9


def test_der_seed_der_simulation_ist_ein_regler_mit_standard():
    assert C.DEFAULT_SEED == 20261207 and 0 <= C.DEFAULT_SEED <= C.SEED_MAX
