"""Zufall: ganzzahliger SplitMix64, mit numpy über ganze Blöcke gerechnet.

Herkunft: Vorlage `tools/templates/rng_splitmix64_exact.py` aus dem Website-Repo (Klasse `SplitMix64`). Die Ganzzahlfolge ist dieselbe wie dort
(`tests/test_zufall.py` vergleicht sie), aber hier als Zählerfolge vektorisiert: der k-te Wert ist mix(Startwert + k * 0x9E3779B97F4A7C15).
Die Vorlage rechnet Logarithmen mit `decimal` bitgleich auf allen Plattformen, braucht dafür aber (einmalige Messung, eine exponentielle Ziehung) rund 43 Mikrosekunden; eine Live-Rechnung
braucht Millionen Zahlen. Darum kommen die Gleitkomma-Umformungen hier aus numpy, und die Tests vergleichen Simulationszahlen als Band."""

import numpy as np

MASK = (1 << 64) - 1
GOLDEN = 0x9E3779B97F4A7C15
_C1 = 0xBF58476D1CE4E5B9
_C2 = 0x94D049BB133111EB


def mix_int(z: int) -> int:
    """Ausgabefunktion von SplitMix64 für eine Ganzzahl."""
    z = ((z ^ (z >> 30)) * _C1) & MASK
    z = ((z ^ (z >> 27)) * _C2) & MASK
    return z ^ (z >> 31)


def schluessel(*teile: int) -> int:
    """Startwert eines eigenen Stroms aus (Zufalls-Seed, Wiederholung, Zweck, ...), ohne Python-`hash()`."""
    k = 0x1234567890ABCDEF
    for t in teile:
        k = mix_int((k + GOLDEN + (int(t) & MASK)) & MASK)
    return k


def u64(start: int, n: int) -> np.ndarray:
    """Die ersten n Werte von SplitMix64 mit Startwert `start`."""
    z = np.uint64(start & MASK) + np.uint64(GOLDEN) * np.arange(1, n + 1, dtype=np.uint64)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(_C1)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(_C2)
    return z ^ (z >> np.uint64(31))


def gleich(start: int, n: int) -> np.ndarray:
    """n Zahlen gleichverteilt in [0, 1) mit 53 Bit."""
    return (u64(start, n) >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def exponential(start: int, n: int) -> np.ndarray:
    """n Zahlen, exponentialverteilt mit Mittel 1 (Inversionsverfahren)."""
    return -np.log1p(-gleich(start, n))
