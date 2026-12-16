"""Composants éditoriaux et thème analytique de la démonstration."""

from base64 import b64encode
from html import escape
from math import isfinite
import json

import plotly.graph_objects as go
import streamlit as st

from app.services.data_loader import ROOT


ASSETS = ROOT / "app/redesign/assets"


def svg_uri(name):
    return "data:image/svg+xml;base64," + b64encode((ASSETS / name).read_bytes()).decode("ascii")


MARK = svg_uri("mark.svg")
LOGO = svg_uri("logo.svg")
COLORS = json.loads((ASSETS / "chart_theme.json").read_text(encoding="utf-8"))
ACCENT, INK, MUTED = (COLORS[name] for name in ("accent", "ink", "muted"))
THRESHOLD = COLORS["threshold"]
FONT = "Inter, Segoe UI, system-ui, sans-serif"
PLOT_CONFIG = {"displaylogo": False, "responsive": True, "scrollZoom": False,
               "modeBarButtonsToRemove": ["toImage", "select2d", "lasso2d", "autoScale2d"]}


def number(value, digits=0):
    if value is None or not isfinite(value):
        return "Indisponible"
    return f"{value:,.{digits}f}".replace(",", "\u202f").replace(".", ",").replace("-", "−")


def header(title, description, *, workspace=True, branded=False):
    breadcrumb = (f'<div class="ai-breadcrumb">Espace de travail <span>/</span> {escape(title)}</div>'
                  if workspace else "")
    mark = f'<img class="ai-heading-mark" src="{MARK}" alt="" width="38" height="38">' if branded else ""
    st.html(f'{breadcrumb}<header class="ai-heading"><h1>{mark}<span>{escape(title)}</span></h1>'
            f'<p>{escape(description)}</p></header>')


def metrics_html(items):
    cells = []
    for label, value, note in items:
        style = "ai-number ai-number-text" if value in {"Indisponible", "Non applicable", "Indéfinie"} else "ai-number"
        cells.append(f'<div class="ai-metric"><dt>{escape(label)}</dt>'
                     f'<dd class="{style}">{escape(value)}</dd><dd class="ai-meta">{escape(note)}</dd></div>')
    return f'<dl class="ai-metrics" style="--items:{len(items)}">{"".join(cells)}</dl>'


def section(title, context=""):
    subtitle = f'<p>{escape(context)}</p>' if context else ""
    st.html(f'<header class="ai-section"><h2>{escape(title)}</h2>{subtitle}</header>')


def plot_style(fig, *, height=300, x=None, y=None, legend=False):
    fig.update_layout(template="none", height=height, paper_bgcolor="white", plot_bgcolor="white",
                      font=dict(family=FONT, size=12, color=MUTED), margin=dict(l=50, r=17, t=12, b=48),
                      separators=",\u202f", xaxis_title=x, yaxis_title=y, showlegend=legend,
                      hoverlabel=dict(bgcolor="white", bordercolor=COLORS["grid"], font_color=INK),
                      legend=dict(orientation="h", y=1.03, yanchor="bottom", x=0, font=dict(size=12)))
    fig.update_xaxes(gridcolor=COLORS["grid"], zeroline=False, automargin=True, nticks=8)
    fig.update_yaxes(gridcolor=COLORS["grid"], zeroline=False, automargin=True, nticks=5, rangemode="tozero")
    return fig


def chart(fig, key):
    st.plotly_chart(fig, width="stretch", theme=None, key=key, config=PLOT_CONFIG)


def observed(x, y, label, *, fill=True):
    return go.Scatter(x=list(x), y=list(y), mode="lines", name=label,
                      line=dict(color=ACCENT, width=1.8), fill="tozeroy" if fill else None,
                      fillcolor=COLORS["wash"],
                      hovertemplate="%{y:,.1f}<br>%{x:,.0f}<extra>%{fullData.name}</extra>")


def radio_threshold(fig, limit, *, label=True):
    fig.add_hline(y=limit, line_dash="dash", line_color=THRESHOLD, line_width=1.3,
                  annotation_text=f"Seuil relatif · {number(limit)}" if label else None,
                  annotation_position="top left", annotation_font_color=THRESHOLD)
