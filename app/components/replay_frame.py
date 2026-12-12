"""Publication en un seul bloc de l’instantané de supervision."""

from html import escape
import math

import pandas as pd
from plotly.offline import get_plotlyjs
import streamlit as st

from app.components.charts import history_chart
from app.components.layout import cards_html, number, state_html
from app.services.data_loader import ASSETS
from models.decision_engine import ALERT


@st.cache_resource(show_spinner=False)
def _component():
    return st.components.v2.component("aiwinet_replay_frame", html='<div data-frame-root></div>',
                                     js=(ASSETS / "replay_frame.js").read_text(encoding="utf-8"),
                                     isolate_styles=False)


@st.cache_resource(show_spinner=False)
def _plotly_bundle():
    return get_plotlyjs().encode("utf-8")


def _measure(value, precision=0):
    return number(value, precision) if value is not None and math.isfinite(value) else "Indisponible"


def frame_payload(frame):
    """Générer HTML et graphique à partir d’un seul instantané."""
    current = frame.current
    rank = current.rang_origine if current else None
    count = frame.count
    status = "Terminé" if count == frame.total else "Lecture" if frame.running else "En pause" if count else "Prêt"
    timing = (f" · Rang {rank} · {_measure(frame.elapsed, 2)} s · "
              f"{escape(current.timestamp_origine or 'Horodatage indisponible')}" if current else "")
    markup = (f'<section class="replay-frame" data-rank="{rank if rank is not None else ""}" data-count="{count}">'
              '<div class="replay-progress" role="status">'
              f'{status} · {count}/{frame.total} relevés{timing}</div>'
              f'<progress aria-label="Progression du replay" max="{frame.total}" value="{count}"></progress>')
    if current is None:
        return {"html": markup + '<p class="replay-empty">Démarrez la lecture ou avancez d’un relevé. '
                'Le premier rang utilise l’historique déjà observé.</p></section>', "plot": None}
    values = dict(frame.measurements)
    cls, reg = current.classification, current.regression
    score = (_measure(cls.prediction, 3) if cls else
             "Non applicable" if current.statut_classifieur == "non_applicable" else "Indisponible")
    forecast = reg.prediction if reg else None
    markup += state_html(current)
    markup += cards_html([
        ("PRB UL", _measure(values["prb_ul"]), "Unité source", "cyan"),
        ("PRB DL", _measure(values["prb_dl"]), "Unité source", "blue"),
        ("Débit UL", _measure(values["throughput_ul"], 1), "Unité source", "purple"),
        ("Débit DL", _measure(values["throughput_dl"], 1), "Unité source", "green"),
        ("Délai RLC DL", _measure(values["delay_dl"], 2), "Unité source", "orange"),
        ("Prévision UL à t+5", _measure(forecast, 1), "Unité source", "purple"),
        ("Score XGBoost", score, "Non recalibré" if cls else "Applicabilité", "cyan"),
    ])
    markup += '<div class="replay-columns"><div><h2>Observations disponibles</h2><div data-frame-plot></div></div>'
    markup += '<div class="replay-advice"><h2>Recommandations d’inspection</h2><ul>'
    markup += "".join(f"<li>{escape(item)}</li>" for item in current.recommandations) + "</ul>"
    if current.explication_adaptative:
        markup += f'<p class="replay-context">{escape(current.explication_adaptative)}</p>'
    explanation = cls if current.etat == ALERT and cls else reg
    if explanation:
        markup += "<details><summary>Cinq contributions TreeSHAP</summary><ul>"
        markup += "".join(f'<li>{escape(c.libelle)} <strong>{c.contribution:+.3f}</strong></li>'
                          for c in explanation.contributions)
        markup += f"</ul><p>{escape(explanation.echelle)}</p></details>"
    if current.incident_id:
        label = "Ouverture" if current.nouvelle_notification else "Incident en cours"
        markup += f'<p class="replay-notice">{label} · {escape(current.incident_id)}</p>'
    markup += f'<p class="replay-context">Politique {escape(current.version_politique)}</p></div></div></section>'
    measurements = pd.DataFrame(frame.history, columns=["rang", "prb_ul"]).set_index("rang")
    fig = history_chart(measurements, forecast, rank, frame.horizon, frame.threshold, height=213)
    fig.update_layout(margin=dict(l=52, r=15, t=30, b=34), dragmode="zoom")
    return {"html": markup, "plot": fig.to_json()}


def render_frame(frame):
    payload = frame_payload(frame)
    if payload["plot"]:
        # Enregistrer le paquet installé comme ressource locale cacheable.
        # Le code Plotly n’est ainsi pas retransmis à chaque fragment.
        payload["plotly_url"] = st.runtime.get_instance().media_file_mgr.add(
            _plotly_bundle(), "application/javascript", "aiwinet_replay_plotly", file_name="plotly.min.js"
        )
    _component()(data=payload, key="replay_atomic_frame")
