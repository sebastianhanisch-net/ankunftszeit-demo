"""Handbeispiele H1 bis H5 (Plan, Abschnitt „Handbeispiel von Hand“): von Hand gerechnete Werte gegen die Rechenkerne der Demo. H1 und H2 in exakten Brüchen (die Formelfunktionen
rechnen mit Fraction), H3 gegen die Aufzählung des atomaren Spiels, H4 gegen die Handformeln für N = 2, H5 gegen das Raster-Gleichgewicht."""

import math
from fractions import Fraction as Fr

import pytest

import akz_atomar as A
import akz_endlich as EN
import akz_evaluation as E
import akz_fluid as F
import akz_formeln as FM
import akz_maut as M


def test_h1_vorstellung_in_bruechen():
    v = FM.vorstellung(Fr(12), Fr(1), Fr(2), Fr(1), Fr(3))
    assert v.delta == Fr(3, 4) and v.kosten == 9
    assert (v.t_start, v.t_ende) == (-9, 3)
    assert (v.rate_frueh, v.rate_spaet) == (2, Fr(2, 5))
    assert v.t_umschalt == Fr(-9, 2) and v.q_max == Fr(9, 2)
    # Masse: 2·4,5 + 0,4·7,5 = 9 + 3 = 12
    assert v.rate_frueh * (v.t_umschalt - v.t_start) + v.rate_spaet * (v.t_ende - v.t_umschalt) == 12
    # drei Besucher von Hand: der bei −9 (β·9), der bei −4,5 (α·4,5, abgefertigt bei 0), der bei 3 (γ·3)
    assert v.beta * 9 == 9 and v.alpha * Fr(9, 2) == 9 and v.gamma * 3 == 9
    assert (v.gesamt, v.optimum) == (108, 54)
    # Optimum von Hand: β·9²/2 + γ·3²/2
    assert Fr(1) * 81 / 2 + Fr(3) * 9 / 2 == v.optimum


def test_h1_maut_werte_und_einnahmen_von_hand():
    v = FM.vorstellung(Fr(12), Fr(1), Fr(2), Fr(1), Fr(3))
    assert [FM.feine_maut(t, v) for t in (Fr(-9), Fr(-9, 2), Fr(0), Fr(3))] == [0, Fr(9, 2), 9, 0]
    # Einnahmen = Integral der (stückweise linearen) Maut: Trapez über [−9, 0] und [0, 3]
    integral = (FM.feine_maut(Fr(-9), v) + FM.feine_maut(Fr(0), v)) * 9 / 2 + (FM.feine_maut(Fr(0), v) + FM.feine_maut(Fr(3), v)) * 3 / 2
    assert integral == 54 == FM.einnahmen_fein(v) == v.gesamt - v.optimum
    # Zeit plus Maut ist für jeden Besucher im Block gleich 9
    for t in (Fr(-9), Fr(-5), Fr(-1), Fr(2)):
        assert FM.soll_kosten(t, v.beta, v.gamma) + FM.feine_maut(t, v) == 9


def test_h2_oeffnung_in_bruechen():
    o = FM.oeffnung(Fr(12), Fr(1), Fr(2), Fr(3))
    assert o.kosten == 36 and o.t_start == -18 and o.rate == Fr(2, 5)
    assert o.rate * (-o.t_start + o.t_ende) == 12                       # 2/5 · 30
    assert o.q_oeffnung == Fr(36, 5) == o.rate * 18
    assert o.alpha * 18 == 36 and o.gamma * 12 == 36                  # erster wartet 18; letzter wird bei 12 abgefertigt
    assert o.alpha * o.q_oeffnung + o.gamma * o.q_oeffnung == 36       # der bei 0: wartet 7,2, abgefertigt bei 7,2
    assert (o.gesamt, o.optimum) == (432, 216)


@pytest.mark.parametrize("alpha, gleichgewicht", [(2, False), (3, True), (4, True)])
def test_h3_atomar_wechsel_in_den_besetzten_slot(alpha, gleichgewicht):
    keine = lambda a: 0  # noqa: E731
    block = [0, 1, 1, 1, 0, 0, 0]                                       # Slots −3 … 3, Block auf −2, −1, 0
    jetzt = A.kosten_skaliert(block, -3, 1, A.NEG, 0, alpha, 1, 3, keine, 2)       # mal 2, damit die halben Werte ganz sind
    assert jetzt == 4                                                   # Kosten 2 im Slot −2
    abweichung = A.kosten_skaliert([0, 0, 2, 1, 0, 0, 0], -3, 2, A.NEG, 0, alpha, 1, 3, keine, 2)
    assert abweichung == 1 + alpha                                      # Erwartung 1/2 + α/2, mal 2
    assert (abweichung >= jetzt) == gleichgewicht


def test_h3_der_block_ist_bei_alpha_3_ein_gleichgewicht_bei_alpha_2_keins():
    keine = lambda a: 0  # noqa: E731
    block = [0, 1, 1, 1, 0, 0, 0]
    assert A.ist_gleichgewicht(block, -3, A.NEG, 0, 3, 1, 3, keine, 6)          # Gleichstand zählt als Gleichgewicht
    assert not A.ist_gleichgewicht(block, -3, A.NEG, 0, 2, 1, 2, keine, 6)


def test_h3_aufzaehlung_aller_84_profile_findet_bei_alpha_2_keins_und_bei_3_genau_eins():
    r2 = A.untersuche(3, "vorstellung", 2, 1, 2)
    assert r2["profile"] == 84 and r2["n_gg"] == 0
    r3 = A.untersuche(3, "vorstellung", 3, 1, 3)
    assert r3["n_gg"] == 1 and r3["schlangenfrei"] is True


def test_h4_zwei_besucher_exponentiell_in_geschlossener_form():
    c2 = math.sqrt(3.0)
    online = EN.online_optimum(2, 1.0, 1.0)
    assert online == 1.0                                                # Kosten der Planerin gesamt (je Besucher 1/2)
    assert 2 * c2 / online == pytest.approx(2 * math.sqrt(3.0))         # Preis der Anarchie 3,4641
    fahrplan, luecken = EN.bester_fahrplan(2, 1.0, 1.0, 1.0)
    assert fahrplan == pytest.approx(1 + math.log(2), abs=1e-6) and luecken[0] == pytest.approx(math.log(2), abs=1e-3)
    assert 2 * c2 / fahrplan == pytest.approx(2 * math.sqrt(3.0) / (1 + math.log(2)), abs=1e-5)
    assert 2 * c2 / fahrplan > 2                                        # 2,046
    dt = 0.025
    t0 = -math.ceil(3 * 2.0 / 1.0 / dt) * dt
    c_num, _p = EN.gleichgewicht(2, 1.0, 1.0, 1.0, t0, dt, int((10 - t0) / dt) + 1)
    assert c_num == pytest.approx(c2, abs=0.002)


def test_h5_raster_gegenprobe_zu_h1_und_h2():
    f = M.Fall(12.0, 1.0, 2.0, 1.0, 3.0)
    ras = M.fall_raster(f, 0.05)
    assert M.gleichgewicht(f, ras).c == pytest.approx(9.0, abs=0.05)
    _x, c, _tot, _ras, ab = E.raster_gleichgewicht_oeffnung(f)
    assert c == pytest.approx(36.0, abs=0.2) and ab < 1e-6
    assert F.OFFEN < -1e17
