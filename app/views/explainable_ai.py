"""Lecture des classements globaux et explication locale réelle."""

import plotly.graph_objects as go
import streamlit as st

from app.components.charts import chart, contribution_chart, styled
from app.components.layout import COLORS, cards, heading, number, section
from app.services.data_loader import XAI, final_metrics, measures, read_csv, read_json
from app.services.model_service import explain_at

TASKS = {"classification": "Classification · log-odds", "regression": "Régression · unité source"}
CASES = {
    "Origine au choix": None,
    "998 · Vrai positif": 998, "1081 · Vrai négatif": 1081, "1006 · Fausse alerte": 1006,
    "975 · Faux négatif": 975, "1022 · Anticipation maximale": 1022,
    "1075 · Tentative pour un épisode manqué": 1075, "1117 · Pic fortement sous-estimé": 1117,
}


def choose_case():
    rank = CASES[st.session_state.xai_case]
    if rank is not None:
        st.session_state.xai_rank = rank
        st.session_state.xai_local_task = "regression" if rank == 1117 else "classification"


def render():
    heading("Explainable AI", "Consultez les contributions TreeSHAP des deux modèles verrouillés.", "Explicabilité")
    global_tab, local_tab = st.tabs(["Importance globale", "Explication locale"])
    with global_tab:
        task = st.radio("Modèle global", list(TASKS), format_func=TASKS.get, horizontal=True)
        data = read_csv(f"{XAI}/{task}_feature_importance.csv")
        test = data.query("bloc == 'test'").sort_values("rang_importance")
        variables = test.head(10)["libelle"].tolist()
        fig = go.Figure()
        for block, title, color in [("train", "Entraînement", COLORS["blue"]), ("test", "Test", COLORS["green"])]:
            block_values = data.loc[data.bloc.eq(block)].set_index("libelle").loc[variables[::-1]]
            fig.add_bar(y=block_values.index, x=block_values.moyenne_shap_absolu, orientation="h",
                        name=title, marker_color=color)
        fig.update_layout(barmode="group")
        fig.update_yaxes(automargin=True)
        chart(styled(fig, 390, x=f"Moyenne de |SHAP| · {test.iloc[0]['echelle']}"), "global_shap")
        other = "regression" if task == "classification" else "classification"
        secondary = read_csv(f"{XAI}/{other}_feature_importance.csv").query("bloc == 'test'")
        overlap = test.head(5).loc[test.head(5).variable.isin(secondary.nsmallest(5, "rang_importance").variable)]
        st.write("**Variables communes aux deux top 5 du test** · " + ", ".join(overlap.libelle))
        with st.expander("Classements complets · entraînement et test"):
            st.dataframe(data[["bloc", "rang_importance", "libelle", "moyenne_shap_absolu",
                               "shap_moyen_valeurs_basses", "shap_moyen_valeurs_hautes"]].round(4),
                         width="stretch", hide_index=True)
        st.caption("Chaque modèle conserve sa propre échelle. Les contributions reflètent le comportement du modèle.")

    with local_tab:
        protocol = final_metrics()["protocole"]
        a, b, c = st.columns([1.7, .7, 1.25])
        a.selectbox("Cas scientifiques rétrospectifs", list(CASES), key="xai_case", on_change=choose_case)
        first, last = protocol["rang_debut_inclus"], protocol["rang_fin_inclus"]
        rank = int(b.number_input("Rang de l’observation", first, last, first, step=1, key="xai_rank"))
        task = c.selectbox("Modèle local", list(TASKS), format_func=TASKS.get, key="xai_local_task")
        explanation = explain_at(measures(), rank, task)
        if explanation is None:
            st.info("Classifieur non applicable à cette origine. Sélectionnez le régresseur pour l’expliquer.")
            return
        detail = "Score non recalibré" if task == "classification" else "PRB UL à t+5"
        cards([("Prédiction", number(explanation["prediction"], 3), detail, "purple"),
               ("Valeur de base", number(explanation["valeur_base"], 3), explanation["echelle"], "blue"),
               ("Sortie additive", number(explanation["sortie_additive"], 3), explanation["echelle"], "cyan")])
        contributions = explanation["principales_contributions"]
        st.caption(f"Vert · contribution positive. Rouge · contribution négative. Échelle · {explanation['echelle']}.")
        chart(contribution_chart(contributions, explanation["echelle"]), "local_shap")
        dominant = contributions[0]
        direction = "augmente" if dominant["contribution"] > 0 else "diminue" if dominant["contribution"] < 0 else "laisse stable"
        st.write(f"**{dominant['libelle']}** {direction} la sortie du modèle à cette origine. "
                 "Les cinq barres montrent une partie de la décomposition, classée par amplitude.")
        if task == "classification":
            st.caption("La sigmoïde transforme la sortie additive en score. Les contributions ne sont pas des points de probabilité.")
        st.caption("TreeSHAP décrit les contributions au modèle. Les causes physiques exigent des mesures ou expériences distinctes.")
        with st.expander("Valeurs à l’origine et décomposition complète"):
            total = explanation["valeur_base"] + sum(item["contribution"] for item in explanation["contributions"])
            st.write(f"Base + 23 contributions · **{number(total, 5)}** ({explanation['echelle']}).")
            st.dataframe(explanation["contributions"], width="stretch", hide_index=True)
        metadata = read_json(f"{XAI}/explainability_metadata.json")
        st.caption(f"TreeSHAP · {metadata['historique_releves_origine_incluse']} relevés disponibles à l’origine.")
