"""Accueil et synthèse des résultats définitifs."""

import streamlit as st

from app.components.charts import chart, history_chart
from app.components.layout import cards, goto, heading, number, percent, section
from app.services.data_loader import final_metrics, measures, primary_metrics, read_json
from app.services.model_service import model_health

PIPELINE = {
    "OAI-KPM": ("Mesures 5G", "Trace expérimentale de KPI radio horodatés et ordonnés chronologiquement."),
    "Feature Engineering": ("Historique causal", "Vingt-trois variables enrichies calculées à partir des 21 relevés disponibles."),
    "Classification": ("XGBoost", "Le classifieur évalue un début d’épisode dans les cinq prochains relevés."),
    "Régression": ("XGBoost", "Le régresseur prévoit le niveau de PRB UL au dernier pas de l’horizon."),
    "TreeSHAP": ("Explications locales", "Contributions signées en log-odds pour le classifieur et en unité source pour le régresseur."),
    "Decision Engine": ("Politique versionnée", "État opérationnel, recommandations d’inspection et regroupement d’alertes contiguës."),
    "Dashboard": ("Exploration et replay", "Supervision historique, journal des incidents et consultation scientifique."),
}


def pipeline_diagram(active):
    def node(name):
        selected = " selected" if name == active else ""
        return f'<div class="noc-node{selected}"><strong>{name}</strong><small>{PIPELINE[name][0]}</small></div>'

    arrow = '<span class="noc-arrow" aria-hidden="true">→</span>'
    split = ('<svg class="noc-split" viewBox="0 0 40 74" aria-hidden="true">'
             '<path d="M0 37h10l16-19h11m-27 19 16 19h11 M32 13l5 5-5 5m0 28 5 5-5 5"'
             ' fill="none" stroke="currentColor" stroke-width="2"/></svg>')
    merge = ('<svg class="noc-split" viewBox="0 0 40 74" aria-hidden="true">'
             '<path d="M0 18h10l16 19h11 M0 56h10l16-19 m6-5 5 5-5 5"'
             ' fill="none" stroke="currentColor" stroke-width="2"/></svg>')
    return ('<div class="noc-flow" aria-label="Pipeline radio à deux branches prédictives">'
            + node("OAI-KPM") + arrow + node("Feature Engineering") + split
            + '<div class="noc-branch">' + node("Classification") + node("Régression") + '</div>'
            + merge + node("TreeSHAP") + arrow + node("Decision Engine") + arrow + node("Dashboard") + '</div>')


def render():
    metrics = final_metrics()
    cls, event, reg = primary_metrics()
    data = measures()
    protocol = metrics["protocole"]
    start, end = protocol["rang_debut_inclus"], protocol["rang_fin_inclus"]
    duration = round(data["elapsed_seconds"].iloc[-1] - data["elapsed_seconds"].iloc[0])
    cadence = data["elapsed_seconds"].diff().median()
    horizon = protocol["horizon_releves"]
    heading("AI-WiNet — Predictive Network Intelligence",
            "Supervision intelligente et prédictive des ressources radio 5G.", "Command Center", home=True)
    section("Résultats historiques · test réservé")
    cards([
        ("F1-score", percent(cls["f1"]), "Classification", "cyan"),
        ("Épisodes anticipés", f'{event["episodes_anticipes"]}/{event["episodes_eligibles"]}', "Débuts éligibles", "purple"),
        ("Rappel événementiel", percent(event["rappel_episode"]), "À l’échelle des épisodes", "green"),
        ("Réduction de MAE", percent(reg["gain_mae_vs_persistance_pct"] / 100), "Face à la persistance", "cyan"),
        ("Avance médiane", f'{number(event["delai_median_s"])} s', "Épisodes anticipés", "yellow"),
        ("Horizon", f"≈ {number(horizon * cadence)} s", f"{horizon} relevés", "purple"),
    ])
    left, right = st.columns([2.15, 1])
    with left:
        section("Activité radio UL · bloc de test")
        chart(history_chart(data.iloc[start:end + 1], threshold=protocol["seuil_radio"], height=255), "overview")
    with right:
        section("Trace OAI-KPM")
        cards([("Relevés KPM", number(len(data)), "Mesures expérimentales", "cyan"),
               ("Équipement", number(data["ue_id"].nunique()), "UE observé", "purple"),
               ("Durée", f"{duration // 60} min {duration % 60:02d} s", "Trace complète", "blue"),
               ("Cadence médiane", f"{number(cadence, 2)} s", "Intervalle observé", "green")], cols=2)
        st.button("Ouvrir le Live Replay", on_click=goto, args=("replay",), type="primary", width="stretch")
    section("Architecture de supervision")
    active = st.segmented_control("Étape du pipeline", list(PIPELINE), default="Classification",
                                  key="pipeline_stage", label_visibility="collapsed")
    st.html(pipeline_diagram(active))
    if active:
        st.caption(PIPELINE[active][1])
    with st.expander("Composants et limites scientifiques"):
        policy = read_json("models/decision_policy.json")
        health = model_health()
        st.write(f"Classifieur et régresseur · {sum(x is None for x in health.values())}/2 chargés. "
                 f"Politique · {policy['version']}. Explications · TreeSHAP.")
        st.write("La trace couvre un seul UE. Le seuil décrit une forte utilisation relative. "
                 "Les recommandations orientent l’inspection et leur efficacité reste à valider.")
        st.button("Voir le protocole scientifique", on_click=goto, args=("evaluation",))
