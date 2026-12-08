"""Eingefrorene Messtabellen (erzeugt von `tools/akz_make_tabellen.py`, geprüft mit `--check`) und ihre Zählungen.

akz_tab_atomar.json     Vollaufzählung des atomaren Spiels (23 Instanzen ohne Maut, 16 mit Maut)
akz_tab_einstufig.json  beste einstufige Maut auf dem Parameterraster
akz_tab_typen.json      500 zufällige Zwei-Typen-Instanzen (zwei Zufalls-Seeds zu je 250)"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parent


@lru_cache(maxsize=None)
def _lade(name: str) -> dict:
    return json.loads((HIER / name).read_text(encoding="utf-8"))


def atomar() -> dict:
    return _lade("akz_tab_atomar.json")


def einstufig() -> dict:
    return _lade("akz_tab_einstufig.json")


def typen() -> dict:
    return _lade("akz_tab_typen.json")


def atomar_zaehlung(tab: dict | None = None) -> dict:
    """Zählungen der Aufzählung: Instanzen ohne Maut, davon mit reinem Gleichgewicht; mit Maut dasselbe; alle Gleichgewichte schlangenfrei."""
    z = (tab or atomar())["zeilen"]
    ohne = [r for r in z if not r["maut"]]
    mit = [r for r in z if r["maut"]]
    return {
        "ohne": len(ohne), "ohne_mit_gg": sum(1 for r in ohne if r["n_gg"] > 0),
        "ohne_alle_schlangenfrei": all(r["schlangenfrei"] for r in ohne if r["n_gg"] > 0),
        "mit": len(mit), "mit_mit_gg": sum(1 for r in mit if r["n_gg"] > 0),
        "mit_alle_schlangenfrei": all(r["schlangenfrei"] for r in mit if r["n_gg"] > 0),
        "mit_block_dabei": all(r.get("optimalblock_dabei") for r in mit if r["n_gg"] > 0),
        "profile_max": max(r["profile"] for r in z),
    }


def typen_zaehlung(tab: dict | None = None, schwelle_verlust: float = 0.01) -> dict:
    """Zählungen der Zwei-Typen-Tabelle. `schwelle_verlust`: relative Mehrkosten, ab denen ein Typ als Verlierer zählt (die Tabelle speichert die Kosten, nicht nur die Wahrheitswerte)."""
    z = (tab or typen())["zeilen"]
    g = [r for r in z if r["geloest"]]
    poa = np.array([r["poa"] for r in g])
    ohne = [any(r["kosten_maut"][i] > r["kosten_ohne"][i] * (1 + schwelle_verlust) for i in range(2)) for r in g]
    beide = [all(r["kosten_maut"][i] > r["kosten_ohne"][i] * (1 + schwelle_verlust) for i in range(2)) for r in g]
    mit = [any(r["kosten_maut"][i] - r["rueckzahlung"] > r["kosten_ohne"][i] * (1 + schwelle_verlust) for i in range(2)) for r in g]
    return {
        "instanzen": len(z), "geloest": len(g),
        "poa_ueber_2": int((poa > 2.0).sum()), "poa_unter_2": int((poa < 2.0).sum()), "poa_nahe_2": int((np.abs(poa - 2.0) < 0.01).sum()),
        "poa_mittel": float(poa.mean()), "poa_median": float(np.median(poa)), "poa_min": float(poa.min()), "poa_max": float(poa.max()),
        "verlierer_ohne": int(sum(ohne)), "verlierer_beide": int(sum(beide)), "verlierer_genau_einer": int(sum(ohne)) - int(sum(beide)), "verlierer_mit": int(sum(mit)),
        "abstand_min": float(min(min(r["abstand_mit"]) for r in g)),
        "gewinn_mittel": float(np.mean([r["gewinn"] for r in g])),
        "typ_paare_nahe_schwelle": int(sum(1 for r in g for i in range(2) if abs(r["kosten_maut"][i] / r["kosten_ohne"][i] - 1 - schwelle_verlust) < 0.005)),
    }
