"""Geschlossene Formeln des Fluidmodells (Besucher als Masse, ein Engpass, Kosten linear). Alle Formeln sind selbst hergeleitet (Herleitung in der README und im
Expander „Mathematische Formulierung“); Herkunft des Modells: Vickrey (1969), Arnott/de Palma/Lindsey, im Original nicht gelesen.

Die Funktionen rechnen nur mit `+ − · /` und laufen deshalb mit Gleitkommazahlen und mit `fractions.Fraction` (die Handbeispiele und die Tests rechnen in Brüchen).

Modell F (alle Zahlen sind Modellannahmen): Masse N, ein Engpass mit Kapazität s je Zeiteinheit, Abfertigung in der Reihenfolge des Eintreffens, Wunschzeit t* (Beginn der
Vorstellung bzw. Öffnung). Kosten eines Besuchers: α · Wartezeit + β · max(t* − d, 0) + γ · max(d − t*, 0), d = Zeitpunkt der Abfertigung; Voraussetzung α > β.
„Vorstellung“: der Einlass ist offen, Abfertigung vor t* ist möglich. „Öffnung“: das Tor schließt bis t*, vor t* wird niemand abgefertigt; dann bleibt nur γ."""

from typing import NamedTuple


class Vorstellung(NamedTuple):
    N: object
    s: object
    alpha: object
    beta: object
    gamma: object
    tstar: object
    delta: object        # β·γ/(β+γ)
    kosten: object       # Kosten je Besucher im Gleichgewicht: δ·N/s
    gesamt: object       # Gesamtkosten im Gleichgewicht: δ·N²/s
    optimum: object      # Gesamtkosten der besten Verteilung ohne Schlange: δ·N²/(2s)
    t_start: object      # Beginn der Schlange (früheste Ankunft)
    t_ende: object       # letzte Ankunft = Ende der Abfertigung
    rate_frueh: object   # Ankunftsrate vor der Umschaltzeit: α·s/(α−β)
    rate_spaet: object   # Ankunftsrate danach: α·s/(α+γ)
    t_umschalt: object   # Ankunftszeit, deren Besucher gerade zur Wunschzeit abgefertigt werden
    q_max: object        # größte Schlange (Masse)
    w_max: object        # größte Wartezeit


class Oeffnung(NamedTuple):
    N: object
    s: object
    alpha: object
    gamma: object
    kosten: object       # γ·N/s
    gesamt: object       # γ·N²/s
    optimum: object      # γ·N²/(2s)
    t_start: object      # früheste Ankunft: −γ·N/(α·s)
    t_ende: object       # letzte Ankunft: N/s
    rate: object         # konstante Ankunftsrate α·s/(α+γ)
    q_oeffnung: object   # Schlange bei Öffnung: γ·N/(α+γ)
    w_max: object        # Wartezeit der ersten Ankunft: γ·N/(α·s)


def vorstellung(N, s, alpha, beta, gamma, tstar=0) -> Vorstellung:
    """Gleichgewicht des Vickrey-Engpasses: die Schlange beginnt bei t_s = t* − γN/((β+γ)s), die Ankunftsrate ist erst α·s/(α−β) (> s), nach der Umschaltzeit α·s/(α+γ) (< s)."""
    if not alpha > beta:
        raise ValueError("Das Modell verlangt α > β (Warten kostet mehr als zu frühes Kommen).")
    delta = beta * gamma / (beta + gamma)
    kosten = delta * N / s
    t_start = tstar - gamma * N / ((beta + gamma) * s)
    t_ende = t_start + N / s
    r1 = alpha * s / (alpha - beta)
    r2 = alpha * s / (alpha + gamma)
    # Die Ankunft bei t′ wird bei t* abgefertigt: (r1 − s)(t′ − t_s) = s (t* − t′)
    t_u = (tstar + (r1 - s) * t_start / s) / (1 + (r1 - s) / s)
    q_max = (r1 - s) * (t_u - t_start)
    return Vorstellung(N, s, alpha, beta, gamma, tstar, delta, kosten, kosten * N, kosten * N / 2, t_start, t_ende, r1, r2, t_u, q_max, q_max / s)


def oeffnung(N, s, alpha, gamma) -> Oeffnung:
    """Öffnungsspitze: konstante Ankunftsrate α·s/(α+γ) von −γN/(α·s) bis N/s; bei Öffnung steht eine Schlange von γN/(α+γ)."""
    kosten = gamma * N / s
    return Oeffnung(N, s, alpha, gamma, kosten, kosten * N, kosten * N / 2, -gamma * N / (alpha * s), N / s, alpha * s / (alpha + gamma),
                    gamma * N / (alpha + gamma), gamma * N / (alpha * s))


def soll_kosten(t, beta, gamma, tstar=0):
    """Kosten der Abweichung von der Wunschzeit bei Abfertigung zur Zeit t (ohne Warten)."""
    return beta * max(tstar - t, 0) + gamma * max(t - tstar, 0)


def feine_maut(t, v: Vorstellung):
    """Zeitabhängige Maut, die die Schlange beseitigt: τ(t) = max(0, δN/s − Abweichungskosten(t)). Einnahmen = Hälfte der Gesamtkosten ohne Maut."""
    return max(0, v.kosten - soll_kosten(t, v.beta, v.gamma, v.tstar))


def feine_maut_oeffnung(t, o: Oeffnung):
    """Öffnung: γ·(N/s − t) im Block 0 ≤ t ≤ N/s, davor und danach gilt die Gleichgewichtskostenhöhe bzw. 0."""
    if t < 0:
        return o.kosten
    return max(0, o.gamma * (o.N / o.s - t))


def einnahmen_fein(v: Vorstellung):
    """Einnahmen der feinen Maut = Gesamtkosten ohne minus mit Maut = δN²/(2s)."""
    return v.gesamt - v.optimum


def vorstellung_verlaeufe(v: Vorstellung, n=400, rand=0.12):
    """Ankunftsrate, Schlange (Masse) und Wartezeit über der Zeit aus den Formeln (Gleitkomma, für die Abbildung). Rückgabe (t, rate, q, w)."""
    import numpy as np

    span = float(v.t_ende - v.t_start)
    t = np.linspace(float(v.t_start) - rand * span, float(v.t_ende) + rand * span, n)
    ts, tu, te = float(v.t_start), float(v.t_umschalt), float(v.t_ende)
    r1, r2, s = float(v.rate_frueh), float(v.rate_spaet), float(v.s)
    rate = np.where((t >= ts) & (t < tu), r1, np.where((t >= tu) & (t <= te), r2, 0.0))
    q = np.where((t >= ts) & (t <= tu), (r1 - s) * (t - ts), np.where((t > tu) & (t <= te), float(v.q_max) - (s - r2) * (t - tu), 0.0))
    return t, rate, np.maximum(q, 0.0), np.maximum(q, 0.0) / s


def oeffnung_verlaeufe(o: Oeffnung, n=400, rand=0.08):
    """Wie `vorstellung_verlaeufe` für die Öffnung (Rückgabe (t, rate, q, w))."""
    import numpy as np

    ts, te, s = float(o.t_start), float(o.t_ende), float(o.s)
    span = te - ts
    t = np.linspace(ts - rand * span, te + rand * span, n)
    r = float(o.rate)
    rate = np.where((t >= ts) & (t <= te), r, 0.0)
    # Schlange wächst mit r bis zur Öffnung (t = 0), danach fällt sie mit (s − r)
    q = np.where((t >= ts) & (t <= 0), r * (t - ts), np.where((t > 0) & (t <= te), float(o.q_oeffnung) - (s - r) * t, 0.0))
    return t, rate, np.maximum(q, 0.0), np.maximum(q, 0.0) / s
