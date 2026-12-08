"""Eingefrorene Messtabellen: Aufbau, Zählungen und eine frische Neurechnung eines Teils gegen die Datei (der volle Lauf ist `python tools/akz_make_tabellen.py --check`,
rund drei Minuten Rechenzeit auf einem Kern, gemessen 188 s am 2026-12-07; hier laufen die schnellen Teile: die beste einstufige Maut ganz, die ersten Instanzen je Zufalls-Seed, die Aufzählung bis N = 4)."""

import importlib.util
from pathlib import Path

import pytest

import akz_frozen as Fz
import akz_typen as T

WURZEL = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def werkzeug():
    spec = importlib.util.spec_from_file_location("akz_make_tabellen", WURZEL / "tools" / "akz_make_tabellen.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_einstufig_neu_gerechnet_gleicht_der_tabelle(werkzeug):
    neu = __import__("json").loads(__import__("json").dumps(werkzeug.tab_einstufig()))
    assert werkzeug.vergleiche(Fz.einstufig(), neu) == []
    assert Fz.einstufig()["gleichgewichte"] == 360 == len(Fz.einstufig()["breiten"]) * len(Fz.einstufig()["hoehen"]) * len(Fz.einstufig()["beginne"])


def test_typen_erste_instanzen_neu_gerechnet_gleichen_der_tabelle(werkzeug):
    neu = __import__("json").loads(__import__("json").dumps(werkzeug.tab_typen(schnell=3)))
    alt = Fz.typen()
    erwartet = [z for z in alt["zeilen"] if z["nr"] < 3]
    assert len(erwartet) == 6 and werkzeug.vergleiche(erwartet, neu["zeilen"]) == []


def test_typen_tabelle_aufbau_und_zaehlung():
    tab = Fz.typen()
    assert tab["seeds"] == [20261207, 20261208] and tab["je_seed"] == 250 and len(tab["zeilen"]) == 500
    assert sorted({(z["seed"], z["nr"]) for z in tab["zeilen"]}) == sorted((s, n) for s in tab["seeds"] for n in range(250))
    z = Fz.typen_zaehlung()
    assert z["instanzen"] == 500 and z["geloest"] == sum(1 for r in tab["zeilen"] if r["geloest"])
    assert z["poa_ueber_2"] + z["poa_unter_2"] <= z["geloest"] and z["verlierer_beide"] <= z["verlierer_ohne"] and z["verlierer_genau_einer"] == z["verlierer_ohne"] - z["verlierer_beide"]
    # Schwelle null zählt mindestens so viele Verlierer wie jede höhere Schwelle
    reihe = [Fz.typen_zaehlung(None, s)["verlierer_ohne"] for s in (0.0, 0.005, 0.01, 0.02, 0.05)]
    assert reihe == sorted(reihe, reverse=True)
    # Instanzen der Tabelle sind die des Generators
    for r in tab["zeilen"][:5] + tab["zeilen"][250:255]:
        tp = T.zufaellige_instanz(r["seed"], r["nr"])
        assert (tp.anteil, list(tp.t1), list(tp.t2)) == (r["anteil"], r["t1"], r["t2"])


def test_atomar_tabelle_aufbau_und_zaehlung():
    z = Fz.atomar_zaehlung()
    assert (z["ohne"], z["ohne_mit_gg"], z["mit"], z["mit_mit_gg"]) == (23, 3, 16, 16)
    assert z["ohne_alle_schlangenfrei"] and z["mit_alle_schlangenfrei"] and z["mit_block_dabei"]
    tab = Fz.atomar()["zeilen"]
    assert all(r["profile"] > 0 for r in tab) and max(r["profile"] for r in tab) == z["profile_max"]


def test_vergleiche_erkennt_abweichungen(werkzeug):
    assert werkzeug.vergleiche({"a": [1.0, 2.0]}, {"a": [1.0, 2.0 * (1 + 1e-7)]}) == []
    assert len(werkzeug.vergleiche({"a": [1.0, 2.0]}, {"a": [1.0, 2.1]})) == 1
    assert len(werkzeug.vergleiche({"a": 1}, {"a": 1, "b": 2})) == 1
    assert len(werkzeug.vergleiche({"a": [1]}, {"a": [1, 2]})) == 1
