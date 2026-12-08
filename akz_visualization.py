"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import akz_constants as C
import akz_formeln as FM

_RAND = dict(l=55, r=20, t=40, b=45)


def rate_glatt(x, dt):
    """Ankunftsrate aus der Masse je Rasterfach, über zwei benachbarte Fächer gemittelt: das Raster-Gleichgewicht springt von Fach zu Fach um den Mittelwert (Rastermerkmal)."""
    return np.convolve(np.asarray(x, dtype=float) / dt, [0.5, 0.5], mode="same")


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _basis(fig, hoehe=380):
    fig.update_layout(height=hoehe, margin=_RAND, legend=dict(orientation="h", y=-0.22), plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified")
    return lock_axes(fig)


def _zwei_zeilen(hoehe=520):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, subplot_titles=("Ankunftsrate (Besucher je Zeiteinheit)", "Schlange (Besucher)"))
    fig.update_layout(height=hoehe, margin=_RAND, legend=dict(orientation="h", y=-0.14), plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified")
    fig.update_xaxes(title_text="Zeit bezogen auf die Wunschzeit (Zeiteinheiten)", row=2, col=1)
    return fig


def _rate_und_schlange(fig, t, rate, q, s, name="Gleichgewicht", farbe=C.COLOR_RATE, nur_schlange=False):
    if not nur_schlange:
        fig.add_trace(go.Scatter(x=t, y=rate, mode="lines", line=dict(color=farbe, width=3, shape="hv"), name=f"Ankunftsrate ({name})",
                                 hovertemplate="%{y:.2f}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=t, y=q, mode="lines", line=dict(color=C.COLOR_QUEUE, width=3), name=f"Schlange ({name})", fill="tozeroy",
                             fillcolor="rgba(192,80,77,0.15)", hovertemplate="%{y:.1f}<extra></extra>"), row=2, col=1)


def vorstellung(v: FM.Vorstellung) -> go.Figure:
    """E1: Ankunftsrate und Schlange der Vorstellung (Formeln), Kapazität als Linie, Wunschzeit als Marke."""
    t, rate, q, _ = FM.vorstellung_verlaeufe(v)
    fig = _zwei_zeilen()
    _rate_und_schlange(fig, t, rate, q, float(v.s))
    fig.add_hline(y=float(v.s), line=dict(color=C.COLOR_OPT, dash="dash"), row=1, col=1, annotation_text="Kapazität", annotation_position="top left")
    fig.add_vline(x=float(v.tstar), line=dict(color="#555555", dash="dot"))
    return lock_axes(fig)


def oeffnung(o: FM.Oeffnung) -> go.Figure:
    """E2: Ankunftsrate und Schlange der Öffnungsspitze (Formeln); das Tor öffnet bei 0."""
    t, rate, q, _ = FM.oeffnung_verlaeufe(o)
    fig = _zwei_zeilen()
    _rate_und_schlange(fig, t, rate, q, float(o.s))
    fig.add_hline(y=float(o.s), line=dict(color=C.COLOR_OPT, dash="dash"), row=1, col=1, annotation_text="Kapazität", annotation_position="top left")
    fig.add_vline(x=0.0, line=dict(color="#555555", dash="dot"))
    return lock_axes(fig)


def raster_vergleich(ras, x_raster, v: FM.Vorstellung) -> go.Figure:
    """Gleichgewicht auf dem Raster (Punkte) gegen die Formel (Linie): Ankunftsrate."""
    t, rate, _, _ = FM.vorstellung_verlaeufe(v)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=rate, mode="lines", line=dict(color=C.COLOR_RATE, width=3), name="Formel"))
    fig.add_trace(go.Scatter(x=ras.mitte, y=rate_glatt(x_raster, ras.dt), mode="markers", marker=dict(color=C.COLOR_TOLL, size=4), name="Raster-Gleichgewicht"))
    fig.update_xaxes(title_text="Zeit bezogen auf die Wunschzeit")
    fig.update_yaxes(title_text="Ankunftsrate")
    return _basis(fig, 320)


def maut(ras, toll, x_mit, x_ohne, f) -> go.Figure:
    """E3: Maut über der Zeit (Fläche) und Ankunftsrate mit und ohne Maut."""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, subplot_titles=("Maut (Kosteneinheiten)", "Ankunftsrate (Besucher je Zeiteinheit)"))
    fig.add_trace(go.Scatter(x=ras.mitte, y=toll, mode="lines", line=dict(color=C.COLOR_TOLL, width=3, shape="hv"), fill="tozeroy", fillcolor="rgba(230,159,0,0.2)",
                             name="Maut", hovertemplate="%{y:.1f}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=ras.mitte, y=rate_glatt(x_ohne, ras.dt), mode="lines", line=dict(color=C.COLOR_GREY, width=2), name="ohne Maut"), row=2, col=1)
    fig.add_trace(go.Scatter(x=ras.mitte, y=rate_glatt(x_mit, ras.dt), mode="lines", line=dict(color=C.COLOR_RATE, width=3), name="mit Maut"), row=2, col=1)
    fig.add_hline(y=f.s, line=dict(color=C.COLOR_OPT, dash="dash"), row=2, col=1)
    fig.update_xaxes(title_text="Zeit bezogen auf die Wunschzeit (Zeiteinheiten)", row=2, col=1)
    fig.update_layout(height=520, margin=_RAND, legend=dict(orientation="h", y=-0.14), plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified")
    return lock_axes(fig)


def anteile(zeilen, wahl, titel, x_titel, farbe=C.COLOR_RATE) -> go.Figure:
    """Anteil am möglichen Gewinn je Breite (Balken); negative Werte (schlechter als ohne Eingriff) rot; die gewählte Breite ist hervorgehoben."""
    xs = [str(z["breite"]) for z in zeilen]
    ys = [100.0 * z["anteil"] for z in zeilen]
    farben = [C.COLOR_QUEUE if y < 0 else farbe for y in ys]
    umrandung = [3 if z["breite"] == wahl else 0 for z in zeilen]
    fig = go.Figure(go.Bar(x=xs, y=ys, marker=dict(color=farben, line=dict(color="#222222", width=umrandung)), text=[f"{y:.0f} %".replace(".", ",") for y in ys],
                           textposition="outside", hovertemplate="Breite %{x}: %{y:.1f} %<extra></extra>"))
    fig.add_hline(y=0.0, line=dict(color="#555555", width=1))
    unten = min(0.0, min(ys)) * 1.25 - 8
    fig.update_layout(title=titel, xaxis_title=x_titel, yaxis_title="Anteil am möglichen Gewinn (%)", yaxis_range=[unten, 118],
                      height=360, margin=_RAND, plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    fig.update_xaxes(type="category")
    return lock_axes(fig)


def fenster_rate(ras, x_fenster, x_frei, breite, f, block_start) -> go.Figure:
    """E4: Ankunftsrate mit Zeitfenster-Tickets gegen freie Ankunft; Fenstergrenzen als senkrechte Linien."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ras.mitte, y=rate_glatt(x_frei, ras.dt), mode="lines", line=dict(color=C.COLOR_GREY, width=2), name="freie Ankunft"))
    fig.add_trace(go.Scatter(x=ras.mitte, y=rate_glatt(x_fenster, ras.dt), mode="lines", line=dict(color=C.COLOR_RATE, width=2, shape="hv"), name=f"Fenster der Breite {breite:g}"))
    if breite >= 3 * ras.dt:
        g = block_start
        while g < block_start + f.N / f.s + 1e-9 and g < ras.mitte[-1]:
            fig.add_vline(x=g, line=dict(color="rgba(80,80,80,0.25)", width=1))
            g += breite
    fig.update_xaxes(title_text="Zeit bezogen auf die Wunschzeit")
    fig.update_yaxes(title_text="Ankunftsrate")
    return _basis(fig, 340)


def typen_kosten(a, namen=("Typ 1", "Typ 2")) -> go.Figure:
    """E5: Kosten je Kopf je Typ: ohne Maut, mit Maut (Zeit plus Maut), mit Maut nach gleicher Rückzahlung."""
    ohne = list(a.kosten_ohne)
    mit = list(a.kosten_maut)
    zurueck = [m - a.rueckzahlung for m in mit]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=list(namen), y=ohne, name="ohne Maut", marker_color=C.COLOR_GREY))
    fig.add_trace(go.Bar(x=list(namen), y=mit, name="mit Maut, vor Rückverteilung", marker_color=C.COLOR_TOLL))
    fig.add_trace(go.Bar(x=list(namen), y=zurueck, name="mit Maut, nach gleicher Rückzahlung", marker_color=C.COLOR_RATE))
    fig.update_layout(barmode="group", title="Kosten je Besucher (Zeit plus Maut)", yaxis_title="Kosteneinheiten", height=360, margin=_RAND,
                      legend=dict(orientation="h", y=-0.22), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def typen_ankunft(a, ras, namen=("Typ 1", "Typ 2")) -> go.Figure:
    """E5: Ankunftsraten beider Typen im Gleichgewicht ohne Maut (Linien) und im Optimum mit Maut (gestrichelt)."""
    x_gg = a.typ_mit_gg.x
    x_opt = a.optimum[0]
    fig = go.Figure()
    for i, farbe in enumerate((C.COLOR_T1, C.COLOR_T2)):
        fig.add_trace(go.Scatter(x=ras.mitte, y=rate_glatt(x_gg[i], ras.dt), mode="lines", line=dict(color=farbe, width=3), name=f"{namen[i]} ohne Maut"))
        fig.add_trace(go.Scatter(x=ras.mitte, y=rate_glatt(x_opt[i], ras.dt), mode="lines", line=dict(color=farbe, width=2, dash="dash"), name=f"{namen[i]} mit Maut"))
    fig.update_xaxes(title_text="Zeit bezogen auf die Wunschzeit")
    fig.update_yaxes(title_text="Ankunftsrate")
    return _basis(fig, 340)


def poa_histogramm(poas) -> go.Figure:
    """E5: Verteilung des Preises der Anarchie über die gelösten zufälligen Instanzen; Marke bei 2."""
    fig = go.Figure(go.Histogram(x=list(poas), xbins=dict(start=1.7, end=2.5, size=0.04), marker_color=C.COLOR_RATE))
    fig.add_vline(x=2.0, line=dict(color=C.COLOR_QUEUE, dash="dash"), annotation_text="2", annotation_position="top")
    fig.update_layout(title="Preis der Anarchie der gelösten Instanzen", xaxis_title="Preis der Anarchie (Zeitkosten Gleichgewicht / Optimum ohne Schlange)",
                      yaxis_title="Zahl der Instanzen", height=330, margin=_RAND, plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    return lock_axes(fig)


def endlich(r: dict) -> go.Figure:
    """E6: Ankunftsverteilung im Gleichgewicht (Masse je Rasterpunkt, zusammengefasst auf Zeiteinheiten) mit Öffnung bei 0."""
    t, p, dt = r["t"], r["p"], r["dt"]
    nb = max(1, int(round(1.0 / dt)))
    k = len(p) // nb * nb
    dicht = p[:k].reshape(-1, nb).sum(axis=1)
    mitte = t[:k].reshape(-1, nb).mean(axis=1)
    fig = go.Figure(go.Bar(x=mitte, y=dicht, marker_color=C.COLOR_RATE, name="Ankünfte je Zeiteinheit", hovertemplate="%{y:.3f}<extra></extra>"))
    fig.add_vline(x=0.0, line=dict(color="#555555", dash="dot"), annotation_text="Öffnung", annotation_position="top")
    fig.update_xaxes(title_text="Ankunftszeit (Bedienzeiten, Tor öffnet bei 0)", range=[float(t[0]), float(min(t[-1], 3.0 * r["N"]))])
    fig.update_yaxes(title_text="Wahrscheinlichkeit je Zeiteinheit")
    return _basis(fig, 340)


def poa_endlich(r: dict) -> go.Figure:
    """E6: Preis der Anarchie nach beiden Definitionen des Optimums, Marke bei 2."""
    namen = ["gegen die Planerin mit Online-Steuerung", "gegen den besten festen Fahrplan"]
    werte = [r["poa_online"], r["poa_fahrplan"]]
    fig = go.Figure(go.Bar(x=namen, y=werte, marker_color=[C.COLOR_QUEUE, C.COLOR_OPT], text=[f"{w:.2f}".replace(".", ",") for w in werte], textposition="outside"))
    fig.add_hline(y=2.0, line=dict(color="#555555", dash="dash"), annotation_text="2", annotation_position="top left")
    fig.update_layout(title="Preis der Anarchie, zwei Definitionen des Optimums", yaxis_title="Kosten Gleichgewicht / Kosten Optimum", yaxis_range=[0, max(werte) * 1.2 + 0.2],
                      height=330, margin=_RAND, plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    return lock_axes(fig)
