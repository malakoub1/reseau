"""Navigation et composants de présentation partagés."""

from base64 import b64encode
from html import escape

import streamlit as st

from app.services.data_loader import ASSETS
from models.decision_engine import ALERT, HIGH, NORMAL, UNAVAILABLE, WATCH

PAGES = {
    "command": "Command Center",
    "analytics": "Network Analytics",
    "predictive": "Predictive Intelligence",
    "xai": "Explainable AI",
    "replay": "Live Replay",
    "evaluation": "Scientific Evaluation",
}
COLORS = {"cyan": "#38BDF8", "blue": "#60A5FA", "purple": "#A78BFA", "green": "#10B981",
          "yellow": "#EAB308", "orange": "#F59E0B", "red": "#EF4444", "muted": "#94A3B8"}
STATE_COLORS = {NORMAL: COLORS["green"], WATCH: COLORS["yellow"], ALERT: COLORS["orange"],
                HIGH: COLORS["red"], UNAVAILABLE: COLORS["muted"]}


def stylesheet():
    st.html(ASSETS / "styles.css")


def goto(page):
    if page != "replay" and "replay_session" in st.session_state:
        st.session_state.replay_session.pause()
    st.session_state["page"] = page
    st.query_params["page"] = page


def sidebar(health):
    logo = b64encode((ASSETS / "logo.svg").read_bytes()).decode("ascii")
    if "page" not in st.session_state:
        selection = st.query_params.get("page", "command")
        st.session_state.page = selection if selection in PAGES else "command"
    with st.sidebar:
        st.html(
            f'<div class="noc-logo"><img src="data:image/svg+xml;base64,{logo}" alt="">'
            '<div><strong>AI-WiNet</strong><small>Predictive Network Intelligence</small></div></div>'
        )
        st.html('<div class="noc-nav-title">Navigation</div>')
        st.radio("Navigation", list(PAGES), format_func=PAGES.get, key="page", label_visibility="collapsed",
                 on_change=lambda: goto(st.session_state.page))
        available = sum(value is None for value in health.values())
        color = COLORS["green"] if available == 2 else COLORS["orange"]
        st.html(f'<div class="noc-sidebar-meta"><strong>Prototype 1.0</strong><br>OAI-KPM · 5G expérimentale'
                '<br>Offline / Historical Replay'
                f'<br><span class="noc-dot" style="background:{color}"></span>'
                f'{available}/2 modèles disponibles</div>')
        for task, error in health.items():
            if error:
                st.caption(f"{task.capitalize()} indisponible · {error}")
    return st.session_state.page


def heading(title, subtitle, label, home=False):
    st.html(f'<header class="noc-header{" home" if home else ""}">'
            f'<div class="noc-eyebrow">{escape(label)}</div>'
            f'<h1>{escape(title)}</h1><p>{escape(subtitle)}</p></header>')


def section(title):
    st.html(f'<h2 class="noc-section">{escape(title)}</h2>')


def cards_html(items, cols=None):
    markup = "".join(
        f'<div class="noc-kpi" data-kpi="{escape(str(label))}" style="--accent:{COLORS[color]}">'
        f'<label>{escape(str(label))}</label><strong>{escape(str(value))}</strong>'
        f'<small>{escape(str(detail))}</small></div>'
        for label, value, detail, color in items
    )
    return f'<div class="noc-kpis" style="--cols:{cols or len(items)}">{markup}</div>'


def cards(items, cols=None):
    st.html(cards_html(items, cols))


def state_html(decision):
    return (f'<div class="noc-state" data-state="{escape(decision.etat)}" style="--state:{STATE_COLORS[decision.etat]}">'
            f'<strong>{escape(decision.etat)}</strong><p>{escape(decision.justification)}</p></div>')


def state_banner(decision):
    st.html(state_html(decision))


def number(value, places=0):
    if value is None:
        return "—"
    return f"{value:,.{places}f}".replace(",", "\u202f").replace(".", ",")


def percent(value, places=1):
    return f"{number(value * 100, places)} %" if value is not None else "—"
