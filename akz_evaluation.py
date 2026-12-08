"""Auswertung: Rechnungen je Reiter und die Verdikte der App als reine Funktionen `verdict_*(...) -> (Art, Text)` (die App ruft `st.<Art>(Text)`; `tests/test_verdicts.py` prüft Schwellen und
jede Zahl im Text an handgesetzten Werten). Alle Zahlen sind Modellannahmen."""

from dataclasses import dataclass

import numpy as np

import akz_constants as C
import akz_endlich as EN
import akz_fluid as F
import akz_formeln as FM
import akz_frozen as Z
import akz_maut as M
import akz_typen as T


@dataclass(frozen=True)
class Settings:
    ansicht: str = C.ANSICHTEN[0]
    n: int = C.DEFAULT_N
    s: float = C.DEFAULT_S
    a: float = C.DEFAULT_A
    b: float = C.DEFAULT_B
    g: float = C.DEFAULT_G
    sw: int = C.DEFAULT_STUFE
    lage: float = C.DEFAULT_LAGE
    h1: float = C.DEFAULT_H1
    b1: float = C.DEFAULT_B1
    w1: float = C.DEFAULT_W1
    tw: int = C.DEFAULT_FENSTER
    anteil: float = C.DEFAULT_ANTEIL
    t1a: float = C.DEFAULT_T1[0]
    t1b: float = C.DEFAULT_T1[1]
    t1g: float = C.DEFAULT_T1[2]
    t2a: float = C.DEFAULT_T2[0]
    t2b: float = C.DEFAULT_T2[1]
    t2g: float = C.DEFAULT_T2[2]
    ne: int = C.DEFAULT_NE
    ea: float = C.DEFAULT_EA
    eb: float = C.DEFAULT_EB
    seed: int = C.DEFAULT_SEED


# --- Zahlformate -----------------------------------------------------------------------------------------------------------------------------------

def zahl(x, stellen=1) -> str:
    """Dezimalkomma, keine Tausendertrennung."""
    return f"{x:.{stellen}f}".replace(".", ",").replace("-", "−")


def prozent(x, stellen=1) -> str:
    """Anteil (0,5 = 50 %) als Prozent mit Dezimalkomma."""
    return zahl(100.0 * x, stellen) + " %"


def punkt(n: int) -> str:
    """Ganze Zahl mit Punkt als Tausendertrennung (deutsch)."""
    return f"{n:,}".replace(",", ".")


def vorzeichen(x, stellen=1) -> str:
    return ("+" if x >= 0 else "−") + zahl(abs(x), stellen)


def ist_standard(f: M.Fall) -> bool:
    """Ist der Fall der Standardfall, für den die eingefrorene Tabelle der besten einstufigen Maut gerechnet wurde (N = 60, s = 1, α = 2, β = 1, γ = 3)?"""
    return (f.N, f.s, f.alpha, f.beta, f.gamma) == (60.0, 1.0, 2.0, 1.0, 3.0)


def fall(s: Settings) -> M.Fall:
    return M.Fall(float(s.n), float(s.s), float(s.a), float(s.b), float(s.g))


# --- Reiter 1: Formeln ------------------------------------------------------------------------------------------------------------------------------

def vorstellung(s: Settings) -> FM.Vorstellung:
    return FM.vorstellung(float(s.n), float(s.s), float(s.a), float(s.b), float(s.g))


def oeffnung(s: Settings) -> FM.Oeffnung:
    return FM.oeffnung(float(s.n), float(s.s), float(s.a), float(s.g))


def raster_gleichgewicht_vorstellung(f: M.Fall):
    """Gleichgewicht der Vorstellung auf dem Raster (andere Rechnung als die Formel) mit Abweichungstest; Rückgabe (Ergebnis, Raster)."""
    ras = M.fall_raster(f)
    return M.gleichgewicht(f, ras), ras


def raster_gleichgewicht_oeffnung(f: M.Fall):
    """Gleichgewicht der Öffnung auf dem Raster: Tor schließt bis t* = 0; Rückgabe (x, c, Zeitkosten, Raster, Abweichung)."""
    v = FM.oeffnung(f.N, f.s, f.alpha, f.gamma)
    laenge = float(v.t_ende - v.t_start)
    dt = float(np.round(laenge / 600.0, 4))
    ras = F.raster(float(v.t_start) - 0.2 * laenge, float(v.t_ende) + 0.2 * laenge, dt)
    typ = (f.alpha, 0.0, f.gamma)
    x, c, _ = F.gleichgewicht_1(typ, f.N, ras, f.s, 0.0, 0.0)
    tot, _, _ = F.zeitkosten_gesamt(x, [typ], ras, f.s, 0.0, 0.0)
    return x, c, tot, ras, F.abweichung(x, (c,), [typ], ras, f.s, 0.0, 0.0)


def verdict_vorstellung(v: FM.Vorstellung) -> tuple[str, str]:
    return "success", (
        f"Bei {zahl(float(v.N), 0)} Besuchern, Kapazität {zahl(float(v.s), 2)} je Zeiteinheit und Kostensätzen {zahl(float(v.alpha), 2)} (Warten), {zahl(float(v.beta), 2)} (zu früh) und "
        f"{zahl(float(v.gamma), 2)} (zu spät) kostet jeder Besucher **{zahl(float(v.kosten), 1)}** Kosteneinheiten, in der besten Verteilung ohne Schlange im Mittel nur {zahl(float(v.kosten) / 2, 1)}. "
        f"Die Schlange erreicht {zahl(float(v.q_max), 1)} Besucher ({zahl(float(v.w_max), 1)} Zeiteinheiten Wartezeit); der Preis der Anarchie ist **2**. "
        f"Gilt für gleiche Besucher mit linearen Kosten, α > β, ein Engpass, bekannte Kapazität, Gleichgewicht ohne Lernen über Tage.")


def verdict_oeffnung(o: FM.Oeffnung) -> tuple[str, str]:
    return "success", (
        f"Die ersten Besucher kommen {zahl(-float(o.t_start), 1)} Zeiteinheiten vor der Öffnung; bei Öffnung steht eine Schlange von {zahl(float(o.q_oeffnung), 1)} Besuchern; "
        f"jeder Besucher kostet **{zahl(float(o.kosten), 1)}** (beste Verteilung, im Mittel: {zahl(float(o.kosten) / 2, 1)}), der Preis der Anarchie ist 2. "
        f"Gilt für {zahl(float(o.N), 0)} Besucher, Kostensätze {zahl(float(o.alpha), 2)} (Warten) und {zahl(float(o.gamma), 2)} (zu spät) und gleiche Besucher; "
        f"bei wenigen Besuchern mit zufälliger Bedienzeit weicht der Preis der Anarchie ab (Reiter „Wer verliert?“).")


# --- Reiter 2: Maut und Fenster ------------------------------------------------------------------------------------------------------------------------

def maut_fein_rechnung(f: M.Fall):
    """Gleichgewicht mit feiner Maut auf dem Raster. Rückgabe (Ergebnis, Raster, Maut-Profil)."""
    ras = M.fall_raster(f)
    toll = M.maut_fein(f, ras)
    return M.gleichgewicht(f, ras, toll), ras, toll


def stufen_reihe(f: M.Fall, lage: float):
    """Gemittelte Maut je Stufenbreite: Zeilen mit Breite, Anteil am Gewinn der feinen Maut (siehe `maut_stufen`), Wartezeit, Einnahmen."""
    ras = M.fall_raster(f)
    fein = M.maut_fein(f, ras)
    v = f.formel
    voll = M.gleichgewicht(f, ras, fein)
    gewinn_fein = float(v.gesamt) - voll.zeitkosten
    zeilen = []
    for W in C.STUFEN_BREITEN:
        toll = M.maut_stufen(fein, ras, float(W), float(v.t_start), lage)
        e = M.gleichgewicht(f, ras, toll)
        zeilen.append({"breite": W, "anteil": (float(v.gesamt) - e.zeitkosten) / gewinn_fein, "zeitkosten": e.zeitkosten, "wartezeit_max": e.wartezeit_max,
                       "einnahmen": float((e.x * toll).sum())})
    return zeilen


def einstufig_rechnung(f: M.Fall, hoehe: float, beginn: float, breite: float):
    ras = M.fall_raster(f)
    toll = M.maut_einstufig(ras, hoehe, beginn, breite)
    e = M.gleichgewicht(f, ras, toll)
    return e, ras, toll


def fenster_reihe(f: M.Fall):
    """Zeitfenster-Tickets für alle Fensterbreiten: Anteil am möglichen Gewinn (negativ: schlechter als ohne Fenster), Zeitkosten, größte Wartezeit."""
    ras = M.fall_raster(f)
    zeilen = []
    for W in C.FENSTER_BREITEN:
        e = M.tickets(f, ras, float(W))
        zeilen.append({"breite": W, "anteil": e.anteil, "zeitkosten": e.zeitkosten, "wartezeit_max": e.wartezeit_max})
    return zeilen


def fenster_einzeln(f: M.Fall, breite: float):
    ras = M.fall_raster(f)
    return M.tickets(f, ras, breite), ras


def verdict_maut_fein(f: M.Fall, e: M.Ergebnis, zeit_ohne: float, kosten_je_ohne: float, kosten_je_mit: float) -> tuple[str, str]:
    halb = e.zeitkosten / zeit_ohne
    return "success", (
        f"Die feine Maut senkt die Zeitkosten von {zahl(zeit_ohne, 0)} auf {zahl(e.zeitkosten, 0)} ({prozent(1 - halb, 0)} weniger) und nimmt {zahl(e.einnahmen, 0)} ein; die größte Wartezeit "
        f"ist {zahl(e.wartezeit_max, 1)}. Jeder Besucher zahlt zusammen (Zeit und Maut) {zahl(kosten_je_mit, 1)} gegen {zahl(kosten_je_ohne, 1)} ohne Maut, **vor** der Verwendung der "
        f"Einnahmen. Gilt für gleiche Besucher, lineare Kosten und eine zeitstetige Maut.")


def verdict_stufen(zeilen: list[dict], lage: float) -> tuple[str, str]:
    teile = ", ".join(f"{z['breite']}: {prozent(z['anteil'], 0)}" for z in zeilen)
    nach_lage = "Stufen beginnen am Blockbeginn" if lage == 0 else "Stufen um eine halbe Stufenbreite verschoben"
    hoch = [z for z in zeilen if z["breite"] > 1 and z["anteil"] > zeilen[zeilen.index(z) - 1]["anteil"]]
    zusatz = (" Die Reihe ist **nicht** monoton: bei Breite " + ", ".join(str(z["breite"]) for z in hoch) + " ist der Anteil größer als bei der nächstkleineren Breite.") if hoch \
        else " Die Reihe fällt mit der Stufenbreite."
    return "info", f"Anteil am Gewinn der feinen Maut bei Stufenbreite ({nach_lage}): {teile}." + zusatz


def verdict_einstufig(e: M.Ergebnis, hoehe: float, beginn: float, breite: float, fein_zeit: float, bestes: dict | None) -> tuple[str, str]:
    text = (f"Die eine Stufe (Höhe {zahl(hoehe, 0)}, von {zahl(beginn, 0)} bis {zahl(beginn + breite, 0)}) schafft **{prozent(e.anteil, 1)}** des möglichen Gewinns "
            f"(Zeitkosten {zahl(e.zeitkosten, 0)}, größte Wartezeit {zahl(e.wartezeit_max, 1)}).")
    if bestes is not None:
        text += (f" Beste einstufige Maut auf dem Parameterraster der Demo (Standardfall, {bestes['gleichgewichte']} Gleichgewichte, Rasterbreite {zahl(bestes['raster_dt'], 2)}): "
                 f"Höhe {zahl(bestes['hoehe'], 0)}, von {zahl(bestes['beginn'], 0)} bis {zahl(bestes['beginn'] + bestes['breite'], 0)}, {prozent(bestes['anteil'], 1)}; "
                 "das Raster der Parameter ist grob, der Wert ist ein Mindestwert für „beste“.")
    return "info", text


def verdict_fenster(zeilen: list[dict], breite: int) -> tuple[str, str]:
    aktuell = next(z for z in zeilen if z["breite"] == breite)
    gut = [z for z in zeilen if z["anteil"] >= 0.5]
    schlecht = [z for z in zeilen if z["anteil"] < 0]
    teile = (f"mindestens die Hälfte des möglichen Gewinns bei {len(gut)} von {len(zeilen)} gemessenen Breiten ({', '.join(str(z['breite']) for z in gut)})" if gut
             else "bei keiner gemessenen Breite die Hälfte des möglichen Gewinns")
    if schlecht:
        teile += (f"; die Zeitkosten sind **höher** als ohne Fenster bei {len(schlecht)} Breiten ({', '.join(str(z['breite']) for z in schlecht)}: "
                  f"{', '.join(prozent(z['anteil'], 0) for z in schlecht)} des möglichen Gewinns)")
    art = "warning" if aktuell["anteil"] < 0 else "info"
    return art, (f"Bei Fenstern von {breite} Zeiteinheiten Breite: Anteil am möglichen Gewinn **{prozent(aktuell['anteil'], 1)}** (Zeitkosten {zahl(aktuell['zeitkosten'], 0)}). Über alle "
                 f"gemessenen Breiten: {teile}. Voraussetzung: Besucher im selben Rasterfach sind eine Masse in zufälliger Reihenfolge, gleiche Besucher, Fenster ab Blockbeginn.")


# --- Reiter 3: zwei Typen ---------------------------------------------------------------------------------------------------------------------------

def typen_von(s: Settings) -> T.Typen:
    return T.Typen(float(s.anteil), (float(s.t1a), float(s.t1a) * float(s.t1b), float(s.t1a) * float(s.t1g)),
                   (float(s.t2a), float(s.t2a) * float(s.t2b), float(s.t2a) * float(s.t2g)))


def verdict_typen_instanz(a: T.Auswertung | None, tp: T.Typen) -> tuple[str, str]:
    if a is None:
        return "warning", "Für diese Einstellung hat der Löser kein Gleichgewicht gefunden, das den eigenen Abweichungstest besteht; nichts wird ausgewertet."
    namen = ("Typ 1", "Typ 2")
    verl = [namen[i] for i in range(2) if a.verlierer_ohne[i]]
    lage = "innerhalb von 0,02 um 2 (im Rasterfehler)" if abs(a.poa - 2.0) < 0.02 else ("über 2" if a.poa > 2 else "unter 2")
    kopf = (f"Preis der Anarchie {zahl(a.poa, 2)} ({lage}), die Maut vermeidet {prozent(a.gewinn, 0)} der Zeitkosten und nimmt {zahl(a.einnahmen, 0)} ein.")
    if verl:
        satz = (f" Ohne Rückverteilung zahlt **{' und '.join(verl)}** mit Maut (Zeit plus Maut) mehr als ohne ({', '.join(f'{namen[i]}: {zahl(a.kosten_maut[i], 1)} gegen {zahl(a.kosten_ohne[i], 1)}' for i in range(2) if a.verlierer_ohne[i])}). "
                f"Mit gleicher Rückzahlung von {zahl(a.rueckzahlung, 1)} je Besucher " + ("zahlt trotzdem " + " und ".join(namen[i] for i in range(2) if a.verlierer_mit[i]) + " mehr."
                                                                                       if any(a.verlierer_mit) else "verliert kein Typ."))
        return "warning", kopf + satz
    return "info", kopf + " Kein Typ zahlt mit Maut (Zeit plus Maut) mehr als ohne (Schwelle 1 % Mehrkosten)."


def verdict_typen_tabelle(z: dict) -> tuple[str, str]:
    return "info", (
        f"Von {z['instanzen']} zufälligen Zwei-Typen-Instanzen (Zufalls-Seeds 20261207 und 20261208, je 250; Modellannahmen) hat der Löser {z['geloest']} gelöst. Preis der Anarchie über 2 in {z['poa_ueber_2']}, "
        f"unter 2 in {z['poa_unter_2']} Instanzen (Median {zahl(z['poa_median'], 2)}, {z['poa_nahe_2']} Instanzen liegen innerhalb von 0,01 um 2). Ohne Rückverteilung zahlt in **{z['verlierer_ohne']}** Instanzen mindestens "
        f"ein Typ mit Maut mehr als ohne (Schwelle 1 % Mehrkosten; in {z['verlierer_beide']} davon beide Typen); mit gleicher Rückzahlung je Besucher in **{z['verlierer_mit']}**. Die Zahl der Verlierer hängt an der Schwelle (Tabelle).")


# --- Reiter 3: wenige Besucher ----------------------------------------------------------------------------------------------------------------------

def endlich_raster(N: int, alpha: float, beta: float, dt: float = C.DT_ENDLICH):
    t0 = -np.ceil((2.0 * beta * N / alpha + 3.0) / dt) * dt
    K = int((2.0 * N + 8.0 - t0) / dt) + 1
    return float(t0), dt, K


def endlich_rechnung(N: int, alpha: float, beta: float, mu: float = C.MU):
    """Gleichgewicht, beide Preise der Anarchie, Fahrplan. Rückgabe ein Wörterbuch."""
    t0, dt, K = endlich_raster(N, alpha, beta)
    c, p = EN.gleichgewicht(N, alpha, beta, mu, t0, dt, K, iters=40)
    t = t0 + np.arange(K) * dt
    online = EN.online_optimum(N, beta, mu)
    fp, luecken = EN.bester_fahrplan(N, alpha, beta, mu)
    return {"N": N, "alpha": alpha, "beta": beta, "c": c, "p": p, "t": t, "t0": t0, "dt": dt, "K": K, "online": online, "fahrplan": fp, "luecken": luecken,
            "poa_online": N * c / online, "poa_fahrplan": N * c / fp, "anteil_vor": float(p[t < -1e-12].sum()), "fluid_c": beta * N / mu}


def verdict_endlich(r: dict) -> tuple[str, str]:
    art = "info"
    unter = r["poa_fahrplan"] < 2.0
    return art, (
        f"Bei {r['N']} Besuchern (α = {zahl(r['alpha'], 1)}, β = {zahl(r['beta'], 1)}, Bedienrate 1) ist der Preis der Anarchie **{zahl(r['poa_online'], 2)}** gegen die Planerin mit Online-Steuerung "
        f"(Gesamtkosten {zahl(r['online'], 1)}) und **{zahl(r['poa_fahrplan'], 2)}** gegen den besten festen Fahrplan (Gesamtkosten {zahl(r['fahrplan'], 1)}); der Fahrplan-Wert liegt "
        f"{'unter' if unter else 'nicht unter'} 2. {prozent(r['anteil_vor'], 0)} der Ankünfte liegen vor der Öffnung. Die Definition des Optimums gehört zur Zahl; der „beste Fahrplan“ ist numerisch gesucht, nicht bewiesen.")


# --- Ergänzungen: Rechnungen, die die App je Reiter braucht --------------------------------------------------------------------------------------------

def eingriff_fein(f: M.Fall):
    """Gleichgewicht ohne und mit feiner Maut: Rückgabe (ohne, mit, Raster, Maut-Profil)."""
    ras = M.fall_raster(f)
    ohne = M.gleichgewicht(f, ras)
    toll = M.maut_fein(f, ras)
    mit = M.gleichgewicht(f, ras, toll)
    return ohne, mit, ras, toll


def stufen_einzeln(f: M.Fall, breite: float, lage: float):
    """Eine gemittelte Stufenmaut: Rückgabe (Ergebnis, Raster, Maut-Profil)."""
    ras = M.fall_raster(f)
    fein = M.maut_fein(f, ras)
    toll = M.maut_stufen(fein, ras, float(breite), float(f.formel.t_start), lage)
    return M.gleichgewicht(f, ras, toll), ras, toll


def bestes_einstufig(f: M.Fall):
    """Beste einstufige Maut der eingefrorenen Tabelle, nur für den Standardfall (sonst None)."""
    return Z.einstufig() if ist_standard(f) else None


def endlich_tabelle(alpha: float, beta: float, ns=range(C.NE_MIN, C.NE_MAX + 1)) -> list[dict]:
    """Kosten je Besucher und beide Preise der Anarchie für N = 2 bis 10 bei gleichen α, β."""
    zeilen = []
    for n in ns:
        r = endlich_rechnung(n, alpha, beta)
        zeilen.append({"N": n, "kosten": r["c"], "poa_online": r["poa_online"], "poa_fahrplan": r["poa_fahrplan"], "anteil_vor": r["anteil_vor"]})
    return zeilen


def endlich_simulation(r: dict, laeufe: int, seed: int):
    """Ereignissimulation zur Gleichgewichtsverteilung (Mittel der Kosten je Besucher, Standardfehler)."""
    return EN.simulation(r["p"], r["N"], r["alpha"], r["beta"], C.MU, r["t0"], r["dt"], laeufe, seed)


def verdict_simulation(mittel: float, se: float, c: float, laeufe: int, seed: int) -> tuple[str, str]:
    abstand = abs(mittel - c) / se
    art = "info" if abstand <= 3.0 else "warning"
    return art, (f"Simulation mit {punkt(laeufe)} Läufen (Zufalls-Seed {seed}): Kosten je Besucher {zahl(mittel, 3)} ± {zahl(se, 3)} (Standardfehler), Rechnung {zahl(c, 3)}; "
                 f"der Abstand beträgt {zahl(abstand, 1)} Standardfehler. Die Simulation rechnet unabhängig von der Vorwärtsrechnung, aber auf demselben Zeitraster.")


def schwellen_tabelle() -> list[dict]:
    """Zahl der Verlierer in der eingefrorenen Tabelle je Schwelle der Mehrkosten (ohne und mit gleicher Rückzahlung)."""
    zeilen = []
    for schwelle in (0.0, 0.005, 0.01, 0.02, 0.05):
        z = Z.typen_zaehlung(None, schwelle)
        zeilen.append({"schwelle": schwelle, "ohne": z["verlierer_ohne"], "beide": z["verlierer_beide"], "mit": z["verlierer_mit"]})
    return zeilen


def verdict_atomar(z: dict) -> tuple[str, str]:
    return "info", (f"Von {z['ohne']} aufgezählten Instanzen ohne Maut (N = 3 bis 7) hat in {z['ohne_mit_gg']} ein reines Gleichgewicht"
                    f"{' (alle schlangenfrei)' if z['ohne_alle_schlangenfrei'] else ''}; mit Maut je Ankunftsfenster haben {z['mit_mit_gg']} von {z['mit']} Instanzen eines"
                    f"{', alle schlangenfrei' if z['mit_alle_schlangenfrei'] else ''}{' und der Optimalblock ist jeweils darunter' if z['mit_block_dabei'] else ''}. "
                    f"Mit Maut ist das Ergebnis durch den Bau der Maut, die den besten Block auf gleiche Kosten bringt, weitgehend vorgegeben. "
                    f"Gerechnet: je Instanz alle Belegungen (höchstens {punkt(z['profile_max'])} Profile), exakt in ganzen Zahlen.")
