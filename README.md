# Wann kommen die Besucher? Warum so viele vor der Öffnung – Streamlit-Demo

Fall-Demo für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (`demos.html`), Gruppe „Freizeit & Veranstaltungen“. **Anwendungsbeispiel, keine Beratung; alle Daten sind erfunden.** Ein erfundener Weihnachtsmarkt hat **einen Einlass**; jeder Besucher wählt selbst, wann er kommt: früh kommen, spät kommen und Warten in der Schlange kosten (linear, Warten kostet mehr als frühes Kommen). Drei Reiter: **Viele kommen vor der Öffnung** (Vickrey-Engpass: Vorstellung mit offenem Einlass und Öffnungsspitze bei geschlossenem Tor), **Eingriffe: Maut und Fenster** (feine, in Stufen gemittelte und einstufige Maut; Zeitfenster-Tickets) und **Wer verliert?** (zwei Besuchertypen, wenige Besucher mit zufälliger Bedienzeit). Rechenwege: geschlossene Formeln, ein Raster-Gleichgewicht mit unabhängigem Abweichungstest, ein Transportproblem für Optimum und Maut, eine Vorwärtsrechnung über Zustände für wenige Besucher, die Aufzählung des atomaren Spiels in exakten Ganzzahlen, eine Ereignissimulation und drei eingefrorene Messtabellen.

## Warum dieses Problem

Die meisten kommen vor der Wunschzeit, obwohl die Kapazität für alle reicht (Standardfall: bei offenem Einlass 54 von 60, also 90 %; bei geschlossenem Tor vor der Öffnung 36 von 60, also 60 %): wer früh kommt, spart die Kosten des späten Kommens; die Schlange, die so entsteht, kostet alle gleich viel (Wartezeit, zu frühes oder zu spätes Kommen). Im Gleichgewicht (niemand gewinnt, wenn er allein seine Ankunftszeit ändert) kostet im Mittel jeder Besucher doppelt so viel wie im Mittel in der besten Verteilung ohne Schlange (45,0 gegen 22,5; in der besten Verteilung zahlen die Einzelnen je nach Platz im Block 0 bis 45). Die Demo rechnet das, fragt, was eine Maut oder Zeitfenster daran ändern, und misst die Gegenfälle, in denen das schöne Bild zerfällt: Zeitfenster von 20 und 30 Zeiteinheiten Breite sind im Modell (Standardfall, Masse im Rasterfach) **schlechter** als keine, in 380 von 500 zufälligen Zwei-Typen-Instanzen zahlt ohne Rückverteilung ein Typ mit Maut mehr als ohne, und bei wenigen Besuchern hängt der „Preis der Anarchie“ an der Definition des Optimums. Herkunft des Modells: Vickrey (1969) und Arnott, de Palma und Lindsey; die Originale sind hier **nicht gelesen**, die Formeln sind selbst hergeleitet und gegen eine zweite Rechnung geprüft.

## Befunde und Korrekturen gegenüber dem Plan

Gegenüber `PLAN-ankunftszeit.md` (Vormessung vom 2026-12-07) gilt nach der Neumessung in der Demo:

* **Zwei Typen: ein neuer Löser.** Der Löser der Vormessung bestand seine eigene Gleichgewichtsprüfung nur in 197 von 500 Instanzen. Er ist ersetzt (Schranken für die Kostenniveaus aus den Einzeltyp-Kosten statt eines Bereichs von 0 bis 600, Glättung bei Gleichstand, Massentoleranz auf die Gesamtmasse bezogen, Bisektion endet auf der Seite „zu viel Masse“). Der neue Löser besteht den Abweichungstest (Toleranz 2 %, größter gemessener Wert 1,0 %; die Prüfung rechnet die Schlange anders als der Löser, teilt mit ihm aber Raster und Annahme „Masse im Fach“) in **500 von 500** Instanzen (eigene Zufalls-Seeds 20261207 und 20261208, je 250 Instanzen; die Instanzen des Plans sind nicht dieselben). Zahlen daher anders: Preis der Anarchie über 2 in 349 von 500 (Plan: 148 von 197), ohne Rückverteilung zahlt ein Typ drauf in 380 von 500 bei 1 % Schwelle (Plan: 165 von 197), mit gleicher Rückzahlung je Kopf in 0 von 500 (Plan: 0 von 197). Die Zahl der Verlierer hängt an der Schwelle (434 / 406 / 380 / 335 / 230 bei 0 / 0,5 / 1 / 2 / 5 %).
* **Stufenmaut: Lage der Stufen.** Der Plan mischte zwei Lagen der Stufen (Stufen am Beginn des Blocks und um die halbe Breite verschoben). Die Demo zeigt beide: Anteil am Gewinn der feinen Maut 90,3 / 83,6 / 67,0 / 53,5 / 43,9 / 36,4 / 25,6 / 31,6 % bei Breite 1, 2, 5, 10, 15, 20, 30, 60 (Stufen am Blockbeginn; Plan: 35,1 / 32,7 / 22,0 bei 15, 30, 60) und 90,8 / 82,6 / 67,8 / 50,1 / 40,0 / 42,0 / 30,1 / −2,9 % (verschoben). Die Reihe ist in beiden Lagen **nicht monoton**, aber an anderen Stellen als im Plan. Die Nachkommastellen gelten für Rasterbreite 0,1; bei 0,05 weichen sie um bis zu 0,6 Prozentpunkte ab, die Nichtmonotonie und das negative Vorzeichen bei Breite 60 (verschoben) bleiben.
* **Einstufige Maut:** 47,8 % auf dem groben Parameterraster (Höhe 20, von −35 bis 5, Rasterbreite 0,25; Plan: 46,4 % bei Höhe 24); die Standardstufe der Seitenleiste (Höhe 20, −35, Breite 40) gibt 47,6 % bei Rasterbreite 0,1. Beides sind Mindestwerte für „beste“.
* **Zeitfenster-Tickets:** Abweichungen vom Plan bei Breite 2 (92,1 % gegen 94,5 %) und Breite 60 (+0,1 % gegen −0,3 %: ein Fenster so breit wie der Block ist freie Ankunft, der Wert liegt bei null, die Nachkommastelle hängt am Raster: „ohne Eingriff“ und „Optimum“ stehen als geschlossene Formelwerte 2700 und 1350, der Rasterwert ohne Eingriff ist 2701,2); die übrigen Breiten weichen um höchstens 0,5 Prozentpunkte vom Plan ab (z. B. Breite 6, 10, 12, 20). Breite 20: −29,4 %, Breite 30: −99,7 %. Die Nachkommastellen gelten für Rasterbreite 0,1; bei 0,05 weichen sie um bis zu 0,6 Prozentpunkte ab.
* **Öffnung auf dem Raster:** Kosten je Besucher 179,75 (Plan: 180,10), Gesamtkosten 10.785 (Plan: 10.806); die Formel gibt 180 und 10.800. Die Abweichung ist Rasterfehler (Rasterbreite 0,25 gegen 0,05 im Plan).
* **Preset „Warten kaum teurer als Frühkommen“:** die Schlange wird **länger**, nicht kürzer (die Kosten je Besucher hängen nicht von α ab, nur von β und γ).
* **Nicht gebaut (Plan nennt es):** das Poisson-Modell mit zufälliger Besucherzahl (Glazer/Hassin-artig), die Torschlusszeit, mehr als zwei Typen, die Streuung innerhalb der Zeitfenster (Plan Z5b: gemessen wurde nichts, deshalb auch kein Regler), das Lernen über Tage als Experiment (nur Absatz).

## Modell

* **Fluid (Reiter 1 und 2):** Besucher als Masse $N$, ein Engpass mit Kapazität $s$, Abfertigung in der Reihenfolge der Ankunft, gleiche Besucher, Kosten $\alpha\cdot\text{Wartezeit}+\beta\cdot(t^*-d)^++\gamma\cdot(d-t^*)^+$ mit $d$ = Zeitpunkt der Abfertigung, $\alpha>\beta$. **Vorstellung:** Einlass offen; **Öffnung:** das Tor schließt bis $t^*$, es bleibt nur $\gamma$. Im Gleichgewicht: $c=\delta N/s$ mit $\delta=\beta\gamma/(\beta+\gamma)$, Ankunftsraten $\alpha s/(\alpha-\beta)$ und $\alpha s/(\alpha+\gamma)$; Optimum ohne Schlange $\delta N^2/(2s)$, **Preis der Anarchie 2**; die Kosten je Besucher hängen nicht von α ab. Öffnung: $c=\gamma N/s$.
* **Raster:** Besucher im selben Fach sind eine Masse in zufälliger Reihenfolge, die Kosten im Fach sind die Kosten bei mittlerer Schlange im Fach. Das Raster-Gleichgewicht springt von Fach zu Fach um den Mittelwert (die Abbildungen zeigen den Mittelwert je zwei Fächer; Rastermerkmal, nicht gedeutet).
* **Maut:** feine Maut $\tau(t)=\max(0,\,c-\text{Abweichungskosten}(t))$, in Stufen gemittelt, einstufig. **Zeitfenster-Tickets:** Fenster gleicher Breite mit Kapazität $s\cdot$Breite ab dem Beginn des Blocks, Gleichgewicht Fenster für Fenster mit Restschlange.
* **Zwei Typen:** Anteil und je $(\alpha,\beta,\gamma)$, gemeinsame Wunschzeit, 60 Besucher, Kapazität 1. Optimum und Maut aus einem Transportproblem (HiGHS aus SciPy), die Maut sind die Dualwerte. „Verliert“ heißt mehr als 1 % Mehrkosten gegen ohne Maut.
* **Wenige Besucher (Modell E):** $N$ gleiche Besucher, exponentielle Bedienzeit (Rate 1), Kosten $\alpha\cdot\text{Wartezeit}+\beta\cdot\text{Bedienbeginn}$, Tor öffnet bei 0, Ankunft davor erlaubt; Gleichgewicht auf einem Zeitraster, Vorwärtsrechnung über die Zustände (nicht angekommene, im System). Zwei Definitionen des Optimums: Planerin mit Online-Steuerung und bester fester Fahrplan (numerisch gesucht, nicht bewiesen).
* **Atomares Spiel (nur Prüfung und ein Absatz):** ganzzahlige Zeitfenster, ein Besucher je Fenster abgefertigt; Vollaufzählung aller reinen Gleichgewichte in exakten Ganzzahlen.

Die vollständige Formulierung der Fluid-Formeln steht im 📐-Expander der App.

## Methodik

| Verfahren | Wofür | Wo |
|---|---|---|
| Geschlossene Formeln (`fractions` möglich) | Reiter 1, Vergleichswerte | `akz_formeln.py` |
| Raster-Gleichgewicht (Vorwärts-Sweep, Bisektion über das Kostenniveau) mit Abweichungstest | Gleichgewichte mit und ohne Maut, Tickets, zwei Typen | `akz_fluid.py`, `akz_maut.py` |
| Transportproblem (`scipy.optimize.linprog`, HiGHS), Maut aus den Dualwerten | Optimum und Maut bei zwei Typen | `akz_fluid.py`, `akz_typen.py` |
| Vorwärtsrechnung über Zustände, Bisektion; bester fester Fahrplan (L-BFGS-B, drei Startpunkte) | wenige Besucher | `akz_endlich.py` |
| Ereignissimulation (SplitMix64, Zufalls-Seed) | Prüfung der Gleichgewichtskosten, live auf Knopfdruck | `akz_endlich.py`, `akz_rng.py` |
| Aufzählung aller Belegungen in exakten Ganzzahlen | atomares Spiel | `akz_atomar.py` |
| Eingefrorene Tabellen mit Generator und `--check` | beste einstufige Maut, 500 Zwei-Typen-Instanzen, Aufzählung | `tools/akz_make_tabellen.py`, `akz_tab_*.json` |

Live gerechnet wird alles außer den drei Tabellen; eine Ansicht braucht in der Regel unter einer Sekunde, die Instanz mit zwei Typen und die Tabelle für N = 2 bis 10 einige Sekunden (mit Spinner).

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen sind Modellrechnung mit erfundenen Parametern; sie stehen in `tests/test_claims.py` (Funktion `test_kNN_…`), sofern keine andere Datei steht. Standardfall: 60 Besucher, Kapazität 1, Kostensätze 2 (Warten), 1 (zu früh), 3 (zu spät), Wunschzeit 0.

| Frage | Befund (mit Bedingung) | Test |
|---|---|---|
| Was kostet die Schlange? | Kosten je Besucher 45,0 gegen 22,5 im Mittel der besten Verteilung ohne Schlange (dort zahlt der Einzelne je nach Platz im Block 0 bis 45); Gesamtkosten 2700 gegen 1350: **Preis der Anarchie 2**. Schlange beginnt bei −45, endet bei 15; Raten 2 und 0,4; größte Schlange 22,5. Von den 60 Besuchern kommen 54 (90 %) vor der Wunschzeit 0. Raster: 45,02 und 2701,2 (Abweichungstest unter 10⁻⁹). Gilt für gleiche Besucher, lineare Kosten, α > β, einen Engpass, bekannte Kapazität | `test_k1_…`, `test_oracle_fluid.py` |
| Öffnungsspitze | Kosten je Besucher 180 (beste Verteilung im Mittel 90); früheste Ankunft 90 vor der Öffnung; Schlange bei Öffnung 36; Rate konstant 0,4; von den 60 Besuchern kommen 36 (60 %) vor der Öffnung, 24 danach. Raster: 179,75 | `test_k2_…` |
| Feine Maut | Zeitkosten 2701 → 1350 (−50 %), Einnahmen 1350 (die verschwundenen Zeitkosten), Kosten je Besucher mit Maut 45,00 gegen 45,02 ohne (vor Verwendung der Einnahmen), größte Wartezeit 0 | `test_k3_…`, `test_oracle_maut.py` |
| Maut in Stufen | Anteil am Gewinn der feinen Maut bei Breite 1 / 2 / 5 / 10 / 15 / 20 / 30 / 60: 90,3 / 83,6 / 67,0 / 53,5 / 43,9 / 36,4 / 25,6 / 31,6 % (Stufen am Blockbeginn) und 90,8 / 82,6 / 67,8 / 50,1 / 40,0 / 42,0 / 30,1 / −2,9 % (verschoben): **nicht monoton**, eine Stufe von 60 Breite ist bei der zweiten Lage schlechter als keine Maut. Rasterbreite 0,1; bei 0,05 weichen die Nachkommastellen um bis zu 0,6 Prozentpunkte ab, Nichtmonotonie und Vorzeichen bleiben | `test_k4_…` |
| Eine einzige Stufe | Höhe 20, −35 bis 5: 47,6 % des möglichen Gewinns (Rasterbreite 0,1); beste Stufe auf dem groben Parameterraster (360 Gleichgewichte, Rasterbreite 0,25): 47,8 %, gleiche Stufe; Mindestwert für „beste“ | `test_k5_…` |
| Zeitfenster-Tickets | Anteil am möglichen Gewinn bei Breite 1 / 2 / 3 / 5 / 6 / 10 / 12 / 15 / 20 / 30 / 60: 96,1 / 92,1 / 87,5 / 77,9 / 72,9 / 51,9 / 37,5 / 16,9 / **−29,4 / −99,7** / 0,1 % (bei Breite 60 um null, die Nachkommastelle hängt am Raster: Formelwerte 2700 und 1350 gegen Rasterwert 2701,2); nur bei Breite 20 und 30 sind die Zeitkosten höher als ohne Fenster (3097 und 4046 gegen 2701). Bedingung: Besucher im selben Rasterfach sind eine Masse, Rasterbreite 0,1 (bei 0,05 weichen die Nachkommastellen um bis zu 0,6 Prozentpunkte ab); mit Streuung im Fenster nicht gemessen | `test_k6_…` |
| Reine Gleichgewichte im atomaren Spiel | 3 von 23 aufgezählten Instanzen (N = 3 bis 7) haben eines, alle schlangenfrei; mit Maut je Ankunftsfenster 16 von 16, alle schlangenfrei, der Optimalblock jeweils dabei (die Maut bringt den Optimalblock auf gleiche Kosten, der Befund mit Maut ist dadurch weitgehend vorgegeben und kein unabhängiger Befund); 20 der 23 Instanzen ohne Maut haben kein reines Gleichgewicht (N = 3 bis 7, wenige Kostensätze); höchstens 116.280 Belegungen je Instanz | `test_k7_…`, `test_oracle_aufzaehlung.py` |
| Zwei Typen: Preis der Anarchie | 500 zufällige Instanzen (zwei Zufalls-Seeds zu je 250), alle gelöst: über 2 in 349, unter 2 in 151 (30 liegen innerhalb von 0,01 um 2); Median 2,06, Mittel 2,08, kleinster 1,76, größter 2,47 | `test_k8_…` |
| Zwei Typen: Wer verliert? | Ohne Rückverteilung zahlt in 380 von 500 Instanzen mindestens ein Typ mit Maut mehr als ohne (Schwelle 1 %; genau ein Typ in allen 380); mit gleicher Rückzahlung je Besucher in 0 von 500 (kleinster Abstand der Gewinner 18,8 %). Schwellenreihe (0 / 0,5 / 1 / 2 / 5 %): 434 / 406 / 380 / 335 / 230; beide Typen verlieren: 8 bei Schwelle 0, sonst 0. Mittlere vermiedene Zeitkosten 51,6 % | `test_k8_…` |
| Beispiel der Seitenleiste | Preset „Zwei Besuchertypen“: Preis der Anarchie 1,90, Maut vermeidet 47 % der Zeitkosten, Einnahmen 717; Typ 2 zahlt mit Maut 27,2 gegen 23,8, nach gleicher Rückzahlung (12,0) 15,2 | `test_k9_…` |
| Wenige Besucher | α = β = 1, Bedienrate 1: Kosten je Besucher 1,73 / 3,13 / 4,42 / 5,66 / 6,86 / 8,05 / 9,21 / 10,37 / 11,51 für N = 2 bis 10. Preis der Anarchie gegen die Online-Planerin (für N = 2 exakt 2√3 ≈ 3,46, das Raster der Rasterbreite 0,1 gibt 3,45) 3,45 / 3,13 / 2,95 / 2,83 / 2,75 / 2,68 / 2,63 / 2,59 / 2,56 (für N = 2 bis 10 über 2); gegen den besten festen Fahrplan 2,04 / 1,95 / 1,90 / 1,88 / 1,86 / 1,85 / 1,85 / 1,84 / 1,84 (für N = 3 bis 10 unter 2); beides für α = β = 1, Bedienrate 1, Rasterbreite 0,1; für mehr als 10 Besucher nicht gerechnet. Anteil der Ankünfte vor der Öffnung 83 % (N = 2), 63 % (N = 10) | `test_k10_…`, `test_oracle_endlich.py` |
| Simulation gegen Rechnung | N = 4, 20.000 Läufe, Zufalls-Seed 20261207: 4,43 ± 0,01 gegen 4,42; Band, plattformabhängig in den letzten Stellen | `test_k11_…` |

Die Handbeispiele H1 bis H5 stehen in `tests/test_handbeispiele.py`.

## Ehrliche Grenzen

* **Erfundenes Modell:** keine Park- oder Marktdaten, keine Aussage, dass Besucher so rechnen oder dass ein Betreiber eine Maut erheben könnte; keine Empfehlung zu Sicherheit, Gedränge oder Preisen für reale Veranstaltungen. Keine Behauptung eigener Erfahrung im Freizeit- oder Veranstaltungsgewerbe.
* **Bekannt, nicht neu:** der Preis der Anarchie 2 im Fluidmodell mit gleichen Besuchern ist Lehrbuchwissen; neu ist nur die Anschauung, die Zählung der Gegenfälle und die gemessenen Zahlen.
* **Quellen und wie weit gelesen:** Vickrey (1969) und Arnott, de Palma, Lindsey: nur als Herkunft des Modells genannt, nicht gelesen. Haviv und Ravner, Survey of queueing systems with strategic timing of arrivals (arXiv 2006.12053): bei der Planung nur die ersten 100.000 von 136.560 Zeichen gelesen. Jain, Juneja, Shimkin (2011) und Juneja, Shimkin (2013): nicht im Original, sondern über die Quellensammlung der Handel-Planung (Aussagen dort geprüft); Glazer, Hassin (1983): nur der Titel. Kein Test dieser Demo prüft einen Literaturwert. Die Zahlen dieser Demo sind eigene Rechnung.
* **Masse im Rasterfach:** Stufenmaut und Tickets hängen daran. Der Ansturm am Anfang eines breiten Fensters ist nachgesehen, nicht allgemein bewiesen: bei Breite 20 und 30 drängen im Fenster, in dem die Wunschzeit liegt, alle an den Anfang (20 von 20 im ersten Zehntel bzw. 30 von 30 im ersten Fünftel); im ersten Fenster kommen die meisten gegen Ende, bei Breite 20 kommt im zweiten Fenster die Mehrheit im ersten Drittel (Nachrechnung mit `akz_maut.tickets`); mit Streuung im Fenster ist das Ergebnis vermutlich milder, **nicht gemessen**.
* **Zwei Typen:** nur zwei Typen, 60 Besucher, die Verteilung der Instanzen im Expander der App. Der Abweichungstest prüft, dass das gefundene Ergebnis ein Gleichgewicht ist, nicht, dass es das einzige ist. Die Schwelle von 1 % Mehrkosten ist eine Wahl (Schwellenreihe oben); 43 von 1000 Typ-Instanzen-Paaren liegen innerhalb von 0,5 Prozentpunkten um diese Schwelle.
* **Wenige Besucher:** der „beste feste Fahrplan“ ist numerisch gesucht (L-BFGS-B), nicht bewiesen; das Zeitraster hat eine Breite von 0,1 (der Fehler gegen die geschlossene Formel für N = 2 liegt unter 0,3 %, `test_oracle_endlich.py`); Poisson-Besucherzahlen sind nicht enthalten.
* **Lernen über Tage:** nicht gezeigt. In den Rechnungen zur Planung (nicht Teil der Tests, nicht neu gemessen) erreichte ein gedämpftes Anpassungsverfahren (in vier Einstellungen, nur im Fluidmodell) das Gleichgewicht nicht; kein Satz über Besucher.
* **Nicht gemessen:** Maut bei zufälliger Bedienung, mehr als zwei Typen, stetige Verteilungen der Kostensätze, Torschlusszeit, mehrere Engpässe, unvollständige Information über die Kapazität, der Fall α ≤ β (außerhalb des Modells, die Regler lassen ihn nicht zu).
* **Plattform:** die eingefrorenen Tabellen sind unter Windows mit numpy und SciPy gerechnet (`--check` mit relativer Toleranz 10⁻⁶); auf anderen Plattformen können letzte Stellen abweichen. Die 262 Tests sind unter Linux (Python 3.12, frische Installation) grün, für andere Bibliotheksstände nicht geprüft; der Browser-Check steht aus.

## Tests

* **Orakel** (`tests/test_oracle_fluid.py`, `test_oracle_aufzaehlung.py`, `test_oracle_endlich.py`, `test_oracle_maut.py`): Gleichgewicht aus der geschlossenen Formel gegen den Raster-Löser und gegen eine unabhängige Kostenrechnung (Lindley-Form der Schlange), 40 Zufallsparameter; atomares Spiel gegen eine Aufzählung in Brüchen mit allen Reihenfolgen im selben Slot (N = 3 und 4); Kostenfunktion für wenige Besucher gegen die Aufzählung aller Ankunftsmuster mit Matrixexponential statt Poisson-Kern, N = 2 gegen die geschlossene Formel $c=(\beta/\mu)\sqrt{1+2\alpha/\beta}$, Gleichgewicht gegen die Ereignissimulation; Maut aus den Dualwerten und Gleichgewicht ohne Maut gegen die unabhängige Abweichungsprüfung, Einnahmen gegen den Unterschied der Zeitkosten, Umbenennen der Typen, zwei gleiche Typen.
* **Eigenschaftstests:** Skalierung der Kostensätze, gemeinsame Skalierung von Besucherzahl und Kapazität, Verschiebung der Wunschzeit, Maut null gleich ohne Maut.
* **Handbeispiele** (`tests/test_handbeispiele.py`): H1 und H2 in exakten Brüchen, H3 atomar, H4 für zwei Besucher, H5 Raster.
* **Verdikte** (`tests/test_verdicts.py`): jeder Zweig, jede Zahl im Text, jede Schwelle; **Claims** (`tests/test_claims.py`): jede Zahl der Befunde-Tabelle; **Zufall** (`tests/test_zufall.py`): SplitMix64 gegen eine Schulbuchfassung; **Tabellen** (`tests/test_tabellen.py`): Aufbau, Zählungen, frische Neurechnung eines Teils.
* **Presets, Randfälle, Layout, Oberfläche** (`test_presets.py`, `test_edge_cases.py`, `test_layout.py`, `test_app.py`, `test_app_ansichten.py`, `test_footer.py`, `test_runtime_imports.py`, `test_modul_frisch.py`): alle 32 Ecken der Fluid-Regler, Ecken der Zwei-Typen- und Wenige-Besucher-Regler, jede Änderung eines Reglers hebt die Markierung des Presets auf, AppTest-Rauchtest jeder Ansicht.

Die Suite hat 262 Tests, davon 80 Orakel-Tests und 10 Handbeispiele; sie läuft seriell in rund zwei Minuten (gemessen 132 Sekunden auf dem Entwicklungsrechner, ein Rechenkern, 2026-12-07). Die eingefrorenen Tabellen entstehen mit `python tools/akz_make_tabellen.py` (rund drei Minuten, ein Rechenkern); `--check` rechnet neu und vergleicht.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: drei Ansichten (`st.segmented_control`), Kernfragen, Expander |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `akz_atomar.py` | atomares Spiel, Aufzählung in Ganzzahlen |
| `akz_constants.py` | Regler-Grenzen, Farben, Presets |
| `akz_endlich.py` | wenige Besucher: Gleichgewicht, Preise der Anarchie, Fahrplan, Simulation |
| `akz_evaluation.py` | Zahlenformate, Rechnungen je Reiter, Verdikte (reine Funktionen) |
| `akz_fluid.py` | Raster-Gleichgewicht, Abweichungstest, Transportproblem |
| `akz_formeln.py` | geschlossene Formeln (Vorstellung, Öffnung, Maut) |
| `akz_frozen.py` | liest die eingefrorenen Tabellen und zählt |
| `akz_layout.py` | Fester Kopf (Stylesheet) |
| `akz_maut.py` | Maut-Profile und Zeitfenster-Tickets |
| `akz_presets.py` | Permalink, Presets (Schnellstart in der Seitenleiste), Zufalls-Seed-Button, Werte der nicht gezeichneten Regler |
| `akz_rng.py` | SplitMix64 (vektorisiert) |
| `akz_tab_atomar.json`, `akz_tab_einstufig.json`, `akz_tab_typen.json` | eingefrorene Tabellen |
| `akz_texts.py` | Texte (Einleitung, Annahmen, Grenzen, Formelblock) |
| `akz_typen.py` | zwei Besuchertypen: Gleichgewicht, Optimum, Maut, Verlierer, zufällige Instanzen |
| `akz_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tools/akz_make_tabellen.py` | erzeugt und prüft die eingefrorenen Tabellen |
| `tests/` | Handbeispiele, Orakel, Claims, Verdikte, Zufall, Tabellen, Presets, Randfälle, Layout, AppTest, Footer, Laufzeit-Importe |
| `BAUSTAND.md` | Stand des Baus, Abweichungen vom Plan, offene Punkte |

## Bewusst nicht umgesetzt (und Abgrenzung zu den Nachbar-Demos)

* **Nicht enthalten:** Poisson-Besucherzahl; Torschlusszeit; mehr als zwei Typen und stetige Kostensätze; Maut bei zufälliger Bedienung; Streuung innerhalb der Zeitfenster; Lernen über Tage als Experiment; mehrere Engpässe; der Fall α ≤ β; Daten oder Kostensätze aus der Praxis.
* **`gate-demo`:** dort ist die Wunschzeit der Lkw vorgegeben und das Terminsystem plant; hier entsteht die Ankunftsverteilung aus den Entscheidungen, die Schlange ist Verschwendung im Gleichgewicht, und eine Maut ersetzt Warten durch Zahlen.
* **`maut-demo`, `poa-braess-demo`:** Maut und Preis der Anarchie im statischen Netz mit Wegwahl; hier Zeitwahl an einem Engpass mit Schlange.
* **`schlangenwahl-spieler-demo`:** Beitritt und Wahl nach sichtbarer Länge; der dort nicht gebaute Reiter „Wann komme ich?“ ist hier als Fluidmodell und für wenige Besucher gebaut.
* **`nash-demo`:** reine Gleichgewichte durch Aufzählung; hier der Befund, dass im atomaren Spiel in 20 von 23 gerechneten Instanzen kein reines Gleichgewicht besteht; die Deutung, dass die Schlange erst in gemischten Strategien bzw. im Massenmodell auftritt, ist eine Lesart, kein Messwert.
* **`time-varying-arrivals-demo`, `truck-appointment-demo`, `revenue-management-demo`:** dort ist die Ankunftsrate vorgegeben oder die Planerin vergibt Termine; hier wählen die Besucher selbst.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Die eingefrorenen Tabellen entstehen mit `python tools/akz_make_tabellen.py --tabelle alle --schreiben`; `--check` rechnet neu und vergleicht (rund drei Minuten auf einem Rechenkern).

Gebaut mit Streamlit, Plotly, NumPy und SciPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zum Thema: [Freizeit und Veranstaltungen](https://sebastianhanisch.net/freizeit-veranstaltungen.html).
