"""Erzeugt die eingefrorenen Messtabellen der Demo und prüft sie neu (`--check`).

    python tools/akz_make_tabellen.py --tabelle atomar|einstufig|typen|alle [--schreiben]
    python tools/akz_make_tabellen.py --check [--tabelle ...]      # rechnet neu und vergleicht (Zahlen relativ 1e-6, Zählungen exakt)

Ohne `--schreiben` wird nur gerechnet und angezeigt. Die Tabellen liegen neben `app.py`:
  akz_tab_atomar.json     Vollaufzählung des atomaren Spiels (23 Instanzen ohne, 16 mit Maut), exakte Ganzzahlrechnung (Minuten)
  akz_tab_einstufig.json  beste einstufige Maut auf einem Parameterraster (360 Gleichgewichte, Sekunden)
  akz_tab_typen.json      500 zufällige Zwei-Typen-Instanzen (Zufalls-Seeds 20261207 und 20261208, je 250), gelöst oder nicht gelöst (Minuten)
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import akz_atomar as A  # noqa: E402
import akz_fluid as F  # noqa: E402
import akz_maut as M  # noqa: E402
import akz_typen as T  # noqa: E402

SEEDS_TYPEN = (20261207, 20261208)
ANZAHL_JE_SEED = 250
EINSTUFIG_BREITEN = (10, 20, 30, 40)
EINSTUFIG_HOEHEN = tuple(float(h) for h in np.linspace(4, 40, 10))
EINSTUFIG_BEGINNE = tuple(float(a) for a in np.arange(-45, 0, 5.0))
STANDARD = M.Fall(60.0, 1.0, 2.0, 1.0, 3.0)


def tab_atomar():
    zeilen = []
    for inst in A.INSTANZEN:
        zeilen.append(A.untersuche(*inst))
        print("atomar", inst, zeilen[-1]["n_gg"], flush=True)
    for inst in A.INSTANZEN_MAUT:
        zeilen.append(A.untersuche(*inst, mit_maut=True))
        print("atomar mit Maut", inst, zeilen[-1]["n_gg"], flush=True)
    return {"quelle": "akz_atomar.untersuche", "zeilen": zeilen}


def tab_einstufig():
    ras = M.fall_raster(STANDARD, 0.25)
    best, par, n = M.beste_einstufige(STANDARD, ras, EINSTUFIG_BREITEN, EINSTUFIG_HOEHEN, EINSTUFIG_BEGINNE)
    ras_f = M.fall_raster(STANDARD, 0.25)
    return {"quelle": "akz_maut.beste_einstufige", "raster_dt": 0.25, "gleichgewichte": n, "hoehe": par[0], "beginn": par[1], "breite": par[2],
            "zeitkosten": best.zeitkosten, "anteil": best.anteil, "wartezeit_max": best.wartezeit_max,
            "breiten": list(EINSTUFIG_BREITEN), "hoehen": list(EINSTUFIG_HOEHEN), "beginne": list(EINSTUFIG_BEGINNE), "raster_k": ras_f.K}


def tab_typen(schnell=0):
    zeilen = []
    t0 = time.time()
    for seed in SEEDS_TYPEN:
        for nr in range(ANZAHL_JE_SEED if not schnell else schnell):
            tp = T.zufaellige_instanz(seed, nr)
            r = T.loese(tp)
            z = {"seed": seed, "nr": nr, "anteil": tp.anteil, "t1": list(tp.t1), "t2": list(tp.t2), "geloest": r is not None}
            if r is not None:
                z.update({"poa": r.poa, "gewinn": r.gewinn, "kosten_ohne": list(r.kosten_ohne), "kosten_maut": list(r.kosten_maut), "rueckzahlung": r.rueckzahlung,
                          "verlierer_ohne": list(r.verlierer_ohne), "verlierer_mit": list(r.verlierer_mit), "abstand_mit": list(r.abstand_mit), "einnahmen": r.einnahmen})
            zeilen.append(z)
            if nr % 25 == 0:
                print("typen", seed, nr, round(time.time() - t0), "s", flush=True)
    return {"quelle": "akz_typen.loese", "seeds": list(SEEDS_TYPEN), "je_seed": ANZAHL_JE_SEED if not schnell else schnell, "zeilen": zeilen}


TABELLEN = {"atomar": ("akz_tab_atomar.json", tab_atomar), "einstufig": ("akz_tab_einstufig.json", tab_einstufig), "typen": ("akz_tab_typen.json", tab_typen)}


def vergleiche(a, b, pfad="", fehler=None):
    fehler = [] if fehler is None else fehler
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            fehler.append(f"{pfad}: Schlüssel {sorted(set(a) ^ set(b))}")
        for k in a:
            if k in b:
                vergleiche(a[k], b[k], f"{pfad}/{k}", fehler)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            fehler.append(f"{pfad}: Länge {len(a)} gegen {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            vergleiche(x, y, f"{pfad}[{i}]", fehler)
    elif isinstance(a, float) or isinstance(b, float):
        if not math.isclose(float(a), float(b), rel_tol=1e-6, abs_tol=1e-9):
            fehler.append(f"{pfad}: {a} gegen {b}")
    elif a != b:
        fehler.append(f"{pfad}: {a} gegen {b}")
    return fehler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tabelle", default="alle")
    ap.add_argument("--schreiben", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--schnell", type=int, default=0, help="nur die ersten k Instanzen je Zufalls-Seed der Typen-Tabelle (nur zum Probieren, nie schreiben)")
    arg = ap.parse_args()
    namen = list(TABELLEN) if arg.tabelle == "alle" else [arg.tabelle]
    schlecht = 0
    for name in namen:
        datei, fkt = TABELLEN[name]
        neu = fkt(arg.schnell) if name == "typen" else fkt()
        neu = json.loads(json.dumps(neu))
        pfad = WURZEL / datei
        if arg.check:
            alt = json.loads(pfad.read_text(encoding="utf-8"))
            fehler = vergleiche(alt, neu)
            print(f"{datei}: {'gleich' if not fehler else str(len(fehler)) + ' Abweichungen'}")
            for f in fehler[:20]:
                print("   ", f)
            schlecht += bool(fehler)
        elif arg.schreiben and not arg.schnell:
            pfad.write_text(json.dumps(neu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("geschrieben:", pfad)
        else:
            print(datei, "gerechnet (nicht geschrieben)")
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main())
