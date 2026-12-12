"""Prédiction à une origine isolée et consultation rétrospective distincte."""

import streamlit as st

from app.components.charts import chart, history_chart
from app.components.layout import cards, heading, number, section, state_banner
from app.services.data_loader import final_metrics, measures, prediction_export
from app.services.model_service import decision_at


def render():
    heading("Predictive Intelligence", "Une alerte sur une fenêtre et une prévision ponctuelle à son terme.",
            "XGBoost verrouillés")
    data = measures()
    protocol = final_metrics()["protocole"]
    first, last = protocol["rang_debut_inclus"], protocol["rang_fin_inclus"]
    horizon, radio = protocol["horizon_releves"], protocol["seuil_radio"]
    a, b = st.columns([1, 1])
    rank = int(a.number_input("Rang d’origine · bloc de test", first, last, first, step=1, key="predict_rank"))
    mode = b.radio("Vue", ["À l’origine", "Analyse rétrospective"], horizontal=True, key="predict_mode")
    result = decision_at(data, rank)
    state_banner(result)
    if not result.regression:
        st.error(result.justification)
        return
    local = result.classification
    score = number(local.prediction, 3) if local else "Non applicable"
    decision = ("Alerte positive" if local.prediction >= protocol["seuil_decision"] else "Alerte négative"
                ) if local else "Charge au seuil radio ou au-dessus"
    st.caption(f"Origine · {data.loc[rank, 'timestamp']:%Y-%m-%d %H:%M:%S} UTC")
    st.html(f'<div class="noc-horizon"><span><strong>Origine t</strong><br>Rang {rank}</span>'
            f'<span><strong>Classification</strong><br>Événement dans les relevés t+1 à t+{horizon}</span>'
            f'<span><strong>Régression à t+{horizon}</strong><br>Point au rang {rank + horizon}</span></div>')
    section("Predictive Alerting")
    cards([("PRB UL actuels", number(result.prb_ul_actuels), "Unité source", "cyan"),
           ("Score du classifieur", score, decision, "purple"),
           ("Seuil de décision", number(protocol["seuil_decision"], 2), f"Fenêtre de {horizon} relevés", "orange")])
    st.caption("Le score probabiliste XGBoost n’est pas recalibré.")
    section("Radio Resource Forecasting")
    forecast = result.regression.prediction
    cards([("Prévision XGBoost", number(forecast, 1), f"Point à t+{horizon} · unité source", "purple"),
           ("Prévision de persistance", number(result.prb_ul_actuels), "PRB UL à l’origine", "blue"),
           ("Écart XGBoost − persistance", number(forecast - result.prb_ul_actuels, 1), "Unité source", "cyan"),
           ("Seuil radio", number(radio), "Forte utilisation relative", "orange")])
    if local and (local.prediction >= protocol["seuil_decision"]) != (forecast >= radio):
        if local.prediction >= protocol["seuil_decision"]:
            st.info("Le classifieur signale un début d’épisode dans la fenêtre. La prévision ponctuelle reste "
                    "sous le seuil au dernier relevé de cette fenêtre.")
        else:
            st.info("La prévision ponctuelle atteint le seuil à t+5. Le score du classifieur reste sous "
                    "le seuil de décision pour le début d’épisode dans la fenêtre.")
    chart(history_chart(data.iloc[max(0, rank - 55):rank + 1], forecast, rank, horizon, radio), "prediction_point")
    if mode == "Analyse rétrospective":
        with st.container(border=True):
            section("Résultats observés après l’origine")
            cls, reg = prediction_export("classification"), prediction_export("regression")
            if rank in reg.index:
                row = reg.loc[rank]
                st.write(f"PRB UL observés · **{number(row.retro_prb_ul_t_plus_5)}**. "
                         f"Résidu prévision − observation · **{number(row.retro_residu, 1)}**.")
                if rank in cls.index:
                    st.write(f"Classification · **{cls.loc[rank, 'retro_type_resultat']}** "
                             f"avec cible observée **{cls.loc[rank, 'retro_cible_reelle']}**.")
            else:
                st.info("Cible hors de la trace. Cette origine reste prédictible.")
