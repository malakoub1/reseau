"""Point d’entrée local de la démonstration AI-WiNet 2.0."""

from pathlib import Path
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.redesign import live, pages
from app.redesign.theme import ASSETS, LOGO
from app.services.data_loader import ArtifactError
from app.services.model_service import model_health


def main():
    st.set_page_config(page_title="AI-WiNet", page_icon=str(ASSETS / "favicon.png"),
                       layout="wide", initial_sidebar_state="expanded")
    st.html(ASSETS / "workspace.css")
    live_page = st.Page(live.render, title="Live Intelligence", icon=":material/graphic_eq:", url_path="live")

    def overview():
        pages.overview(live_page)

    routes = [
        st.Page(overview, title="Overview", icon=":material/space_dashboard:", default=True),
        st.Page(pages.analytics, title="Network Analytics", icon=":material/monitoring:", url_path="analytics"),
        live_page,
        st.Page(pages.results, title="Results", icon=":material/assessment:", url_path="results"),
    ]
    page = st.navigation(routes, position="hidden")
    if page.title != "Live Intelligence" and "redesign_replay" in st.session_state:
        st.session_state.redesign_replay.pause()
    with st.sidebar:
        st.html(f'<div class="ai-brand"><img src="{LOGO}" alt="AI-WiNet" width="138" height="33"></div>')
        for route in routes:
            link = st.container(key="ai_nav_current") if route.url_path == page.url_path else st.sidebar
            link.page_link(route, icon=route.icon, width="stretch")
        with st.container(key="ai_mode"):
            available = sum(error is None for error in model_health().values())
            st.html('<div class="ai-side-meta"><div>Mode historique</div>'
                    f'<span class="ai-dot {"normal" if available == 2 else "watch"}"></span>'
                    f'{available}/2 modèles disponibles · Hors ligne</div>')
    try:
        page.run()
    except (ArtifactError, OSError, RuntimeError, ValueError, KeyError) as error:
        st.error(f"Cette vue est indisponible. {error}")


if __name__ == "__main__":
    main()
