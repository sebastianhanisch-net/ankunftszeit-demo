"""Konstanten: Ansichten, Regler-Grenzen, feste Annahmen, Farben und Presets. Alle Zahlen sind Modellannahmen (erfunden), keine Park- oder Marktdaten."""

TITEL = "Wann kommen die Besucher? Warum so viele vor der Öffnung"

ANSICHTEN = ("rush", "eingriffe", "verlierer")
ANSICHT_NAMEN = {"rush": "Viele kommen vor der Öffnung", "eingriffe": "Eingriffe: Maut und Fenster", "verlierer": "Wer verliert?"}

# --- Fluidmodell (Reiter 1 und 2) ---------------------------------------------------------------------------------------------------------------
N_MIN, N_MAX, N_SCHRITT, DEFAULT_N = 20, 120, 5, 60
S_MIN, S_MAX, S_SCHRITT, DEFAULT_S = 0.5, 2.0, 0.25, 1.0
A_MIN, A_MAX, A_SCHRITT, DEFAULT_A = 1.5, 5.0, 0.1, 2.0            # α: Kosten je Zeiteinheit Warten; α > β ist Voraussetzung (B_MAX < A_MIN)
B_MIN, B_MAX, B_SCHRITT, DEFAULT_B = 0.25, 1.25, 0.05, 1.0         # β: zu früh
G_MIN, G_MAX, G_SCHRITT, DEFAULT_G = 0.5, 6.0, 0.25, 3.0           # γ: zu spät

# Reiter 2
STUFEN_BREITEN = (1, 2, 5, 10, 15, 20, 30, 60)                      # Breite der Stufen der gemittelten Maut (Zeiteinheiten)
DEFAULT_STUFE = 10
STUFEN_LAGEN = (0.0, 0.5)                                           # Versatz der Stufengrenzen gegen den Beginn des Blocks in Stufenbreiten
DEFAULT_LAGE = 0.0
LAGE_NAMEN = {0.0: "Stufen beginnen am Blockbeginn", 0.5: "um eine halbe Stufe verschoben"}
H1_MIN, H1_MAX, H1_SCHRITT, DEFAULT_H1 = 2.0, 60.0, 2.0, 20.0       # Höhe der einen Stufe (Kosteneinheiten)
B1_MIN, B1_MAX, B1_SCHRITT, DEFAULT_B1 = -60.0, 10.0, 5.0, -35.0    # Beginn der einen Stufe (Zeiteinheiten bezogen auf die Wunschzeit)
W1_MIN, W1_MAX, W1_SCHRITT, DEFAULT_W1 = 5.0, 60.0, 5.0, 40.0       # Breite der einen Stufe
FENSTER_BREITEN = (1, 2, 3, 5, 6, 10, 12, 15, 20, 30, 60)           # Breite der Zeitfenster-Tickets
DEFAULT_FENSTER = 10

# Reiter 3, Zwei Typen (E5)
ANTEIL_MIN, ANTEIL_MAX, ANTEIL_SCHRITT, DEFAULT_ANTEIL = 0.2, 0.8, 0.05, 0.5
TA_MIN, TA_MAX, TA_SCHRITT = 1.0, 3.0, 0.1       # α des Typs
TB_MIN, TB_MAX, TB_SCHRITT = 0.2, 0.8, 0.05       # β/α des Typs (β < α ist so immer erfüllt)
TG_MIN, TG_MAX, TG_SCHRITT = 0.8, 3.0, 0.1        # γ/α des Typs
DEFAULT_T1 = (2.0, 0.5, 1.5)                      # (α, β/α, γ/α) = (2; 1; 3)
DEFAULT_T2 = (2.0, 0.5, 1.5)
N_ZWEI_TYPEN = 60.0                                                  # Besucherzahl der Zwei-Typen-Instanzen (fest, Kapazität 1)

# Reiter 3, wenige Besucher (E6)
NE_MIN, NE_MAX, DEFAULT_NE = 2, 10, 4
EA_MIN, EA_MAX, EA_SCHRITT, DEFAULT_EA = 0.5, 3.0, 0.5, 1.0
EB_MIN, EB_MAX, EB_SCHRITT, DEFAULT_EB = 0.5, 2.0, 0.5, 1.0
MU = 1.0                                                             # Bedienrate (fest)
DT_ENDLICH = 0.1                                                     # Raster der Ankunftszeiten
SIM_LAEUFE = 20000
SEED_MAX, DEFAULT_SEED = 999_999_999, 20261207

# --- Darstellung ----------------------------------------------------------------------------------------------------------------------------------
COLOR_RATE = "#2F6B65"
COLOR_QUEUE = "#c0504d"
COLOR_OPT = "#4c78a8"
COLOR_TOLL = "#e69f00"
COLOR_T1 = "#2F6B65"
COLOR_T2 = "#8c564b"
COLOR_GREY = "rgba(150,150,150,0.6)"

# --- Presets (Name -> Einstellungen; fehlende Angaben sind die Standardwerte) -------------------------------------------------------------------------
PRESETS = {
    "Weihnachtsmarkt-Öffnung (Voreinstellung)": {"ansicht": "rush"},
    "Warten kaum teurer als Frühkommen": {"ansicht": "rush", "a": 1.5, "b": 1.25},
    "Maut gegen die Schlange": {"ansicht": "eingriffe", "sw": 10},
    "Zeitfenster-Tickets, schmale Fenster": {"ansicht": "eingriffe", "tw": 3},
    "Zeitfenster-Tickets, breite Fenster": {"ansicht": "eingriffe", "tw": 20},
    "Zwei Besuchertypen": {"ansicht": "verlierer", "anteil": 0.5, "t1a": 2.5, "t1b": 0.2, "t1g": 1.6, "t2a": 1.5, "t2b": 0.7, "t2g": 1.0},
    "Wenige Besucher": {"ansicht": "verlierer", "ne": 4},
}
PRESET_HELP = {
    "Weihnachtsmarkt-Öffnung (Voreinstellung)": "60 Besucher, Kapazität 1 je Zeiteinheit, Kostensätze 2 (Warten), 1 (zu früh), 3 (zu spät): die meisten kommen vor der Wunschzeit, obwohl die Kapazität für alle reicht.",
    "Warten kaum teurer als Frühkommen": "Warten kostet 1,5, zu früh kommen 1,25: die Schlange wird länger als im Standardfall; die Kosten je Besucher hängen nicht von α ab, nur von β und γ.",
    "Maut gegen die Schlange": "Der Standardfall mit einer Maut in Stufen von 10 Zeiteinheiten Breite (Reiter 2).",
    "Zeitfenster-Tickets, schmale Fenster": "Fenster von 3 Zeiteinheiten Breite: die Spitze verteilt sich.",
    "Zeitfenster-Tickets, breite Fenster": "Fenster von 20 Zeiteinheiten Breite: im Modell sind die Zeitkosten höher als ohne Fenster.",
    "Zwei Besuchertypen": "Zwei Typen mit verschiedenen Kostensätzen: ein Typ zahlt mit Maut mehr als ohne, solange die Einnahmen nicht zurückverteilt werden.",
    "Wenige Besucher": "Vier Besucher mit exponentieller Bedienzeit: Preis der Anarchie nach zwei Definitionen des Optimums.",
}
