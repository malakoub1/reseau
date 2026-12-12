"""Point d’entrée local de l’application AI-WiNet."""

from pathlib import Path
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.components.layout import sidebar, stylesheet
from app.services.data_loader import ArtifactError
from app.services.model_service import model_health
from app.views import command_center, explainable_ai, live_replay, network_analytics, predictive_intelligence, scientific_evaluation


def main():
    st.set_page_config(page_title="AI-WiNet · Predictive Network Intelligence",
                       page_icon=str(ROOT / "app/assets/logo.svg"), layout="wide", initial_sidebar_state="expanded")
    stylesheet()
    health = model_health()
    page = sidebar(health)
    views = {"command": command_center.render, "analytics": network_analytics.render,
             "predictive": predictive_intelligence.render, "xai": explainable_ai.render,
             "replay": live_replay.render, "evaluation": scientific_evaluation.render}
    try:
        views[page]()
    except (ArtifactError, OSError, ValueError, KeyError) as error:
        st.error(f"Cette vue est indisponible · {error}")


if __name__ == "__main__":
    main()
