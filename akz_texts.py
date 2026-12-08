"""Texte der App: Einleitung, Annahmen, Kernfragen, Erklärungen der Verfahren und der Formelblock.

Zahlen, die aus einer Rechnung stammen, stehen nicht hier, sondern in den Verdikten (`akz_evaluation.py`); hier nur Aussagen, die ohne Zahl gelten.
Display-Gleichungen: je ein Block (`st.latex`); `%` in Formeln immer als `\\%`."""

TITEL = "Wann kommen die Besucher? Warum so viele vor der Öffnung"

EINLEITUNG = """
**Anwendungsbeispiel, keine Beratung; alle Daten sind erfunden.** Ein erfundener Weihnachtsmarkt öffnet um die Wunschzeit **0**; am Einlass wird jeweils ein Besucher nach
dem anderen abgefertigt (**ein Engpass**). Jeder Besucher wählt selbst, wann er kommt: früh kommen kostet, spät kommen kostet, Warten in der Schlange kostet mehr als frühes Kommen.
**Die meisten kommen vor der Wunschzeit, obwohl die Kapazität für alle reicht. Wer zahlt die Schlange, und kann eine Maut sie abschaffen?** Die Demo rechnet das in einem Modell
(Herkunft: Vickrey 1969 und Arnott, de Palma und Lindsey; die Originale sind hier nicht gelesen, die Formeln sind selbst hergeleitet) und zeigt drei Dinge: die Spitze und ihre Kosten
(Reiter 1), was Maut und Zeitfenster-Tickets daran ändern (Reiter 2) und die **Gegenfälle**, in denen das schöne Bild zerfällt: verschiedene Besucher, wenige Besucher (Reiter 3).

Alle Zahlen der App sind Modellannahmen (erfundene Raten, Kapazitäten und Kostensätze), keine Werte eines Parks, Marktes oder Betreibers, und kein Hinweis für
reale Veranstaltungen (weder zu Sicherheit noch zu Gedränge). Jede Zahl gilt nur mit den genannten Voraussetzungen; **ändert sich eine, ändert sich die Zahl.** Wer zuerst ohne Fachbegriffe lesen will, öffnet **💬 In einfachen Worten**.

Weiter unten: die **Kernfragen** und die Expander **🔧 Wie wir das erreichen – vollständiger Methodenvergleich**, **⚠️ Annahmen, Grenzen und bekannte Probleme** und
**📐 Mathematische Formulierung**.
"""

KERNFRAGEN_RUSH = """
* **E1 Warum kommen so viele früh?** Wer früh kommt, spart die Kosten des zu späten Kommens; die Schlange, die dadurch entsteht, kostet alle gleich viel (Wartezeit, zu frühes oder zu spätes Kommen). Im Gleichgewicht ist niemand besser dran, wenn er
  allein seine Ankunftszeit ändert.
* **E2 Wie sieht die Öffnungsspitze aus?** Das Tor bleibt bis zur Wunschzeit zu, niemand wird früher bedient: die Ankunftsrate ist konstant, bis die Schlange abgebaut ist.
"""

KERNFRAGEN_EINGRIFFE = """
* **E3 Kann eine Maut die Schlange abschaffen?** Eine Maut, die über die Zeit so verläuft, dass jeder Ankunftszeitpunkt gleich viel kostet, ersetzt Warten durch Zahlen. Wie viel davon bleibt, wenn die Maut nur
  in Stufen oder als eine einzige Stufe gelten darf?
* **E4 Helfen Zeitfenster-Tickets?** Ein Ticket erlaubt die Ankunft nur in einem Fenster. Schmale Fenster verteilen die Spitze; was passiert bei breiten?
"""

KERNFRAGEN_VERLIERER = """
* **E5 Wer verliert bei einer Maut, wenn die Besucher verschieden sind?** Zwei Typen mit verschiedenen Kostensätzen: im Gleichgewicht stehen sie verschieden in der Schlange, die Maut
  verteilt die Kosten um. Zahlt ein Typ am Ende mehr als ohne Maut, und hilft die gleiche Rückzahlung je Kopf?
* **E6 Und bei wenigen Besuchern?** Das Fluidmodell beschreibt viele Besucher als Masse; wie schnell die Werte bei zufälliger Bedienzeit gegen die Fluidwerte laufen, ist hier nur bis N = 10 gerechnet (dort liegt der Preis der Anarchie gegen die Online-Planerin noch über 2). Bei wenigen, zufälligen Bedienzeiten hängt der „Preis der Anarchie“ an der Definition des Optimums.
"""

ANNAHMEN = [
    "**Ein Engpass** mit fester, bekannter Kapazität; Abfertigung in der Reihenfolge der Ankunft (FCFS).",
    "**Gleiche Besucher** (Reiter 1 und 2) mit **linearen** Kosten: α je Zeiteinheit Warten, β je Zeiteinheit zu früh (Abfertigung vor der Wunschzeit), γ je Zeiteinheit zu spät; α > β.",
    "Besucher sind eine **Masse** (Fluid): Ankünfte im selben Rasterfach kommen in zufälliger Reihenfolge; die Kosten im Fach sind die Kosten bei mittlerer Schlange im Fach.",
    "Jeder Besucher kennt die Kapazität und die Kosten aller; das **Gleichgewicht** wird direkt gerechnet, nicht „erlernt“ (kein Lernen über Tage).",
    "Die Wunschzeit ist für alle gleich (Beginn der Vorstellung bzw. Öffnung).",
    "Reiter 3, wenige Besucher: **exponentielle** Bedienzeiten mit Rate 1, α und β wie am Regler, Kosten α·Wartezeit + β·Bedienbeginn (das Tor öffnet bei 0, Ankunft davor ist erlaubt).",
    "Alle Zahlen sind **erfunden**; die Einheiten (Zeiteinheit, Kosteneinheit) sind frei gewählt.",
]

GRENZEN = """
**Was die Demo nicht zeigt und wo sie angreifbar ist**

* **Reale Veranstaltungen.** Nichts hier ist eine Aussage über Parks, Märkte oder echte Besucher; Raten, Kostensätze und Kapazitäten sind erfunden. Keine Empfehlung zu Sicherheit, Gedränge oder Preisen.
* **Das Gleichgewicht wird gerechnet, nicht erlernt.** Dass Besucher sich über viele Tage an dieses Gleichgewicht anpassen, wird nicht gezeigt: in den Rechnungen zur Planung dieser Demo (nicht Teil der App, nicht neu gemessen)
  erreichte ein gedämpftes Anpassungsverfahren (in vier Einstellungen) das Gleichgewicht nicht. Das ist ein Befund über dieses Verfahren, kein Satz über Besucher.
* **Masse im Rasterfach.** Die Zahlen zu Stufenmaut und Zeitfenster-Tickets hängen an der Annahme, dass Besucher im selben Rasterfach eine Masse in zufälliger Reihenfolge sind. Bei den Tickets ist
  der Ansturm am Anfang eines breiten Fensters ein Merkmal dieser Annahme; eine Streuung der Besucher innerhalb des Fensters ist **nicht gemessen** (der Effekt wäre vermutlich milder).
* **Zwei Typen, kein Kontinuum.** Reiter 3 rechnet zwei Typen; mehr Typen und stetige Verteilungen der Kostensätze sind nicht gerechnet. Die Aussagen über die zufälligen Instanzen gelten für diese Instanzen
  (Verteilung im Expander genannt), nicht für alle Instanzen.
* **Maut bei zufälliger Bedienung** ist nicht gerechnet (nur im Fluid und im atomaren Spiel); eine **Torschlusszeit** (Frist) ebenfalls nicht; mehrere Engpässe nicht.
* **Atomares Spiel (Besucher als Einzelne mit ganzzahligen Zeitfenstern).** In den gerechneten Instanzen (N = 3 bis 7, wenige Kostensätze) haben die meisten kein reines Gleichgewicht (Zählung im Expander; mit Maut ist der Befund durch den Bau der Maut, die den Optimalblock auf gleiche Kosten bringt, weitgehend vorgegeben); die App zeigt deshalb nie „Besucher 17 kommt um 9:42“ als Gleichgewicht.
* **Quellen.** Vickrey (1969) und Arnott, de Palma, Lindsey: nur als Herkunft des Modells genannt, nicht gelesen; die Formeln sind selbst hergeleitet und gegen eine Rasterrechnung geprüft. Der Überblick von
  Haviv und Ravner (arXiv 2006.12053) ist in Teilen gelesen; Jain, Juneja, Shimkin (2011) und Juneja, Shimkin (2013) sind nur über eine Zusammenfassung gelesen. Keine Aussage dieser Demo beansprucht Neuheit:
  die Idee ist Lehrbuch, neu ist nur die Anschauung und die Zählung der Gegenfälle.
"""

FORMEL_TAB = """
**Geschlossene Formeln.** Für gleiche Besucher (Vorstellung, Einlass offen) gilt im Gleichgewicht: wer als Erster und wer als Letzter ankommt, wartet nicht; gleich hohe Kosten verlangen
β·(Wunschzeit − früheste Ankunft) = γ·(späteste Ankunft − Wunschzeit). Daraus folgen die Kosten je Besucher **c = δN/s** mit δ = βγ/(β + γ), die Ankunftsraten **αs/(α−β)** (früh) und
**αs/(α+γ)** (spät) und der Beginn der Schlange. Das Optimum (ein Block ohne Schlange) kostet halb so viel; der Preis der Anarchie ist 2. Öffnung: Kosten **γN/s**, konstante Rate **αs/(α+γ)**.

**Raster-Gleichgewicht (andere Rechnung).** Dieselbe Frage wird zusätzlich auf einem Zeitraster beantwortet: das Gleichgewicht ist die Verteilung der Masse über Rasterfächer, in der kein genutztes
Fach teurer ist als das billigste, mit einer Bisektion über das Kostenniveau. Der **Abweichungstest** prüft das Ergebnis mit einer anderen Kostenfunktion (genutzte Fächer gleich teuer, ungenutzte nicht billiger);
der größte Abstand steht in der App. Die Kosten im Fach sind die Kosten bei mittlerer Schlange im Fach; das Raster weicht deshalb von der Formel ab (der Abstand steht in der App).
"""

MAUT_TAB = """
**Fünf Fassungen, gleicher Fall.**

* **Keine Maut:** das Gleichgewicht. **Feine Maut:** τ(t) = max(0, c − Abweichungskosten(t)), zeitstetig; die Schlange verschwindet, jeder Besucher zahlt Zeit plus Maut so viel wie vorher; die Einnahmen
  sind die verschwundenen Zeitkosten.
* **Maut in Stufen:** die feine Maut über Stufen der gewählten Breite gemittelt (nicht optimiert); die Stufen beginnen am Beginn des Blocks (oder um eine halbe Stufe verschoben). Der Anteil am Gewinn der
  feinen Maut hängt von der Lage der Stufen ab, die Reihe über die Breite ist **nicht monoton**.
* **Eine einzige Stufe** (Höhe, Beginn, Breite am Regler): im Standardfall zeigt die Demo zusätzlich die beste Stufe auf einem **groben** Parameterraster (eingefrorene Tabelle, mit dem Generator neu rechenbar);
  ein feineres Raster kann mehr erreichen: der Wert ist ein Mindestwert für „beste“.
* **Zeitfenster-Tickets:** Fenster gleicher Breite mit der Kapazität s·Breite folgen einander ab dem Beginn des Blocks; wer ein Ticket hat, kommt nur in seinem Fenster; das Gleichgewicht wird Fenster für Fenster
  gerechnet, die Restschlange geht ins nächste Fenster. Ein Fenster so breit wie der Block ist freie Ankunft.

Die Nachkommastellen der Anteile (Stufen und Tickets) hängen an der Rasterbreite (0,1 gegen 0,05: bis 0,6 Prozentpunkte Unterschied); die Nichtmonotonie und das Vorzeichen bei den Tickets von 20 und 30 Breite bleiben.

„Anteil am möglichen Gewinn“ heißt: (Zeitkosten ohne Eingriff − Zeitkosten mit Eingriff) / (Zeitkosten ohne Eingriff − Zeitkosten des Optimums ohne Schlange). **Negativ** heißt: schlechter als ohne Eingriff.
"""

TYPEN_TAB = """
**Zwei Besuchertypen.** Zwei Typen (Anteil, je (α, β, γ)) haben eine gemeinsame Wunschzeit. Das Gleichgewicht ohne Maut rechnet der Löser mit zwei Kostenniveaus und einer verschachtelten Bisektion über die beiden
Niveaus; **Optimum und Maut** kommen aus einem Transportproblem (LP, HiGHS): die Maut sind die Dualwerte. Jedes Ergebnis besteht den **Abweichungstest** (kein genutztes Fach teurer als das billigste, Toleranz 2 %), sonst wird die Instanz
nicht ausgewertet, sondern als „nicht gelöst“ gezählt.

**Die Tabelle der zufälligen Instanzen** ist vorgerechnet (eingefroren, Generator mit `--check`): Anteil Typ 1 ~ U(0,2; 0,8), α₁ ~ U(1; 3), α₂ = α₁ · LogU(0,4; 2,5), β = α · U(0,2; 0,8), γ = α · U(0,8; 3), 60 Besucher,
Kapazität 1, gleiche Wunschzeit, zwei Zufalls-Seeds zu je 250 Instanzen. Das sind Modellannahmen, keine Daten. „Verliert“ heißt hier: **mehr als 1 % Mehrkosten** gegen ohne Maut (Zeit plus Maut je Kopf); die Zahl der Verlierer hängt an
dieser Schwelle (Tabelle unten).

**Nicht untersucht:** ob es zu einer Instanz weitere Gleichgewichte gibt (der Abweichungstest prüft, dass das gefundene eines ist, nicht dass es das einzige ist), und wie sich Typen mit anderen Kostenverhältnissen als in der Verteilung oben verhalten.
"""

ENDLICH_TAB = """
**Wenige Besucher, zufällige Bedienzeit.** N gleiche Besucher, exponentielle Bedienzeit (Rate 1), Tor öffnet bei 0, Ankunft davor ist erlaubt, Kosten α·Wartezeit + β·Bedienbeginn. Ein Besucher, der zum Rasterpunkt k kommt,
hat Kosten, die nur von den früheren Ankünften der anderen und den gleichzeitigen abhängen; deshalb lässt sich die Gleichgewichtsverteilung **vorwärts über die Rasterpunkte** rechnen (Zustände: Zahl der Wartenden und Zahl der noch
nicht Angekommenen), mit einer Bisektion über das Kostenniveau.

**Zwei Definitionen des Optimums.** (a) die **Planerin mit Online-Steuerung**: sie schickt jeden Besucher genau dann, wenn der Einlass frei wird (Kosten β·N(N−1)/(2μ)); (b) der **beste feste Fahrplan**: feste
Abstände zwischen den Ankunftszeiten, vorab festgelegt, numerisch gesucht (nicht bewiesen). Der Preis der Anarchie ist Kosten im Gleichgewicht durch Kosten des Optimums: **die Definition gehört zur Zahl.**

**Simulation (Zufalls-Seed):** eine Ereignissimulation (unabhängig von der Vorwärtsrechnung) prüft die Gleichgewichtskosten; sie rechnet nur auf Knopfdruck.
"""

ATOMAR_TAB = """
**Atomares Spiel (nur Prüfung).** Besucher als Einzelne, ganzzahlige Zeitfenster, ein Besucher je Fenster abgefertigt, Gleichstand zufällig. Die Aufzählung aller Belegungen (exakte Ganzzahlrechnung) fragt, ob es ein
**reines** Gleichgewicht gibt (jeder wählt ein festes Fenster). Die Tabelle ist vorgerechnet; die Zählung steht unten. Lesart (Deutung, kein Messwert): die Schlange tritt erst bei gemischten Strategien bzw. in der Masse auf; im „würfellosen“ Spiel
gibt es sie in den gerechneten Instanzen nicht.
"""

LERNEN_ABSATZ = """
**Warum das Gleichgewicht nicht erlernt, sondern gerechnet wird.** Die Demo zeigt keine Anpassung über viele Tage. In den Rechnungen zur Planung (nicht Teil der App, nicht neu gemessen) erreichte ein gedämpftes Anpassungsverfahren
(in vier Einstellungen) das Gleichgewicht nicht. Deshalb werden Gleichgewichte hier direkt gerechnet. Ob ein anderes Verfahren konvergiert, ist offen; es ist kein Satz über Besucher.
"""

MATHE_LESEHILFE = """
**Gegeben:** Besucherzahl $N$, Kapazität $s$, Kostensätze $\\alpha$ (Warten), $\\beta$ (zu früh), $\\gamma$ (zu spät), $\\alpha>\\beta$, Wunschzeit $t^*=0$. **Gesucht:** die Ankunftsraten im Gleichgewicht, die Kosten je Besucher, das Optimum
ohne Schlange, die Maut, die die Schlange beseitigt. Der Formelblock gilt für gleiche Besucher im Fluidmodell; die Reiter 2 und 3 rechnen Raster- und Zustandsrechnungen, die hier nur genannt sind.

| Symbol | Bedeutung |
|---|---|
| $N,\\ s$ | Besucherzahl (Masse) und Kapazität des Einlasses je Zeiteinheit |
| $\\alpha,\\ \\beta,\\ \\gamma$ | Kostensätze: Warten, zu früh, zu spät |
| $\\delta=\\beta\\gamma/(\\beta+\\gamma)$ | Hilfsgröße: Kosten je Zeiteinheit des Abstands zur Wunschzeit, gemittelt über Frühe und Späte |
| $c$ | Kosten je Besucher im Gleichgewicht |
| $\\tau(t)$ | Maut zur Ankunftszeit $t$ |
| $r_1,\\ r_2$ | Ankunftsrate vor und nach dem Umschaltzeitpunkt |
"""

MATHE_BLOECKE = [
    r"c=\frac{\delta N}{s},\qquad \delta=\frac{\beta\gamma}{\beta+\gamma},\qquad t_s=-\frac{\gamma N}{(\beta+\gamma)\,s},\qquad t_e=t_s+\frac{N}{s}",
    r"r_1=\frac{\alpha s}{\alpha-\beta},\qquad r_2=\frac{\alpha s}{\alpha+\gamma}",
    r"\text{Optimum ohne Schlange: }\ \frac{\delta N^2}{2s},\qquad \text{Gleichgewicht: }\ \frac{\delta N^2}{s},\qquad \text{Preis der Anarchie}=2",
    r"\tau(t)=\max\bigl\{0,\ c-\beta\,(t^*-t)^+-\gamma\,(t-t^*)^+\bigr\},\qquad \text{Einnahmen}=\frac{\delta N^2}{2s}",
    r"\text{Öffnung: }\ c=\frac{\gamma N}{s},\qquad r=\frac{\alpha s}{\alpha+\gamma},\qquad q(0)=\frac{\gamma N}{\alpha+\gamma}",
    r"\text{Anteil am Gewinn}=\frac{Z_{\text{ohne}}-Z_{\text{mit}}}{Z_{\text{ohne}}-Z_{\text{Optimum}}}",
    r"c_k(p)=\text{Basis}_k(p_{<k})+\frac{K\,(N-1)\,p_k}{2},\qquad K=\frac{\alpha+\beta}{\mu}",
]
MATHE_NACH = """
Im letzten Block ist $p_k$ die Wahrscheinlichkeit, dass ein Besucher zum Rasterpunkt $k$ kommt, $\\mu$ die Bedienrate; die Gleichgewichtsverteilung folgt vorwärts aus $p_k=2\\,(c-\\text{Basis}_k)/(K(N-1))$ mit $c$ aus der Masse 1 (Bisektion).
Zahlen im Formelblock sind keine Messungen; die Messungen stehen in der README und in den Tests.
"""
