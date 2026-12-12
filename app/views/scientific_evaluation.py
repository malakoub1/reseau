"""Restitution scientifique des phases validées."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from sklearn.metrics import precision_recall_curve, roc_curve

from app.components.charts import chart, styled
from app.components.layout import COLORS, cards, heading, number, percent, section
from app.services.data_loader import ROOT, artifact, final_metrics, prediction_export, primary_metrics, read_csv, read_json

CLASS_LABELS = {
    "modele": "Méthode", "accuracy": "Exactitude", "balanced_accuracy": "Exactitude équilibrée",
    "precision": "Précision", "recall": "Rappel", "specificity": "Spécificité", "f1": "F1",
    "roc_auc": "Aire ROC", "average_precision": "Précision moyenne", "brier_score": "Score de Brier",
}
REG_LABELS = {
    "modele": "Méthode", "mae": "MAE", "rmse": "RMSE", "r2": "R²", "biais": "Biais",
    "mae_pics": "MAE des pics", "biais_pics": "Biais des pics", "gain_mae_vs_persistance_pct": "Gain MAE (%)",
}
REPORTS = {
    "Phase 01 · Exploration": ("results/EDA_SUMMARY.md", "figures/eda"),
    "Phase 02 · Variables": ("results/phase02/PHASE02_SUMMARY.md", "figures/feature_engineering"),
    "Phase 03 · Modèles": ("results/phase03/PHASE03_SUMMARY.md", "figures/model_training"),
    "Phase 04 · Test réservé": ("results/phase04/PHASE04_SUMMARY.md", "figures/final_evaluation"),
    "Phase 05 · Explicabilité": ("results/phase05/PHASE05_SUMMARY.md", "figures/explainability"),
    "Phase 06 · Décision": ("results/phase06/PHASE06_SUMMARY.md", "figures/decision_engine"),
}


def show_classification(metrics):
    section("Classification · test réservé")
    cls, event, _ = primary_metrics()
    cards([("F1-score", percent(cls["f1"]), "XGBoost · seuil verrouillé", "cyan"),
           ("Exactitude équilibrée", percent(cls["balanced_accuracy"]), "Deux classes", "blue"),
           ("Épisodes anticipés", f'{event["episodes_anticipes"]}/{event["episodes_eligibles"]}', "Débuts éligibles", "purple"),
           ("Avance médiane", f'{number(event["delai_median_s"], 1)} s', "Épisodes anticipés", "green")])
    frame = pd.DataFrame(metrics["classification"]["metriques_par_modele"])
    table = frame[CLASS_LABELS.keys()].rename(columns=CLASS_LABELS)
    st.dataframe(table.round(3), width="stretch", hide_index=True)
    prediction = prediction_export("classification")
    truth, scores = prediction.retro_cible_reelle, prediction.score_xgboost
    fpr, tpr, _ = roc_curve(truth, scores)
    precision, recall, _ = precision_recall_curve(truth, scores)
    x, y = st.columns(2)
    with x:
        section("Courbe ROC")
        fig = go.Figure()
        fig.add_scatter(x=fpr, y=tpr, name="XGBoost", mode="lines", line=dict(color=COLORS["cyan"], width=2))
        fig.add_scatter(x=[0, 1], y=[0, 1], name="Diagonale", mode="lines", line=dict(dash="dash", color="#64748B"))
        chart(styled(fig, 290, x="Taux de faux positifs", y="Taux de vrais positifs"), "eval_roc")
    with y:
        section("Courbe précision–rappel")
        fig = go.Figure(go.Scatter(x=recall, y=precision, name="XGBoost", mode="lines",
                                   line=dict(color=COLORS["green"], shape="hv", width=2)))
        fig.add_hline(y=truth.mean(), line_dash="dot", line_color="#94A3B8", annotation_text="Prévalence")
        chart(styled(fig, 290, x="Rappel", y="Précision"), "eval_pr")
    section("Matrices de confusion")
    cols = st.columns(2)
    cls_name = metrics["classification"]["modele_principal"]
    for container, name in zip(cols, ["Tendance", cls_name]):
        with container:
            match = frame.loc[frame.modele.eq(name)].iloc[0]
            st.caption(name)
            fig = go.Figure(go.Heatmap(z=[[match.tn, match.fp], [match.fn, match.tp]],
                                       x=["Non", "Oui"], y=["Non", "Oui"], texttemplate="%{z}", colorscale="Blues",
                                       showscale=False, zmin=0, zmax=frame[["tn", "fp", "fn", "tp"]].max().max()))
            fig.update_yaxes(autorange="reversed")
            chart(styled(fig, 240, x="Alerte prédite", y="Cible observée"), f"eval_conf_{name}")
    section("Résultats événementiels")
    events = pd.DataFrame(metrics["classification"]["evenements_par_modele"]).rename(columns={
        "modele": "Méthode", "episodes_eligibles": "Éligibles", "episodes_anticipes": "Anticipés",
        "episodes_manques": "Manqués", "rappel_episode": "Rappel épisode", "delai_median_s": "Avance médiane (s)",
        "delai_moyen_s": "Avance moyenne (s)", "delai_min_s": "Avance min. (s)", "delai_max_s": "Avance max. (s)",
        "fausses_alertes": "Faux positifs", "incidents_fausse_alerte": "Incidents de fausse alerte",
    })
    st.dataframe(events.round(3), width="stretch", hide_index=True)


def show_regression(metrics):
    section("Régression · test réservé au véritable instant cible")
    _, _, reg = primary_metrics()
    cards([("MAE XGBoost", number(reg["mae"], 1), "Unité source", "cyan"),
           ("RMSE", number(reg["rmse"], 1), "Unité source", "blue"),
           ("R²", number(reg["r2"], 3), "Test réservé", "purple"),
           ("Biais pendant les pics", number(reg["biais_pics"], 1), "Prévision − observation", "orange")])
    frame = pd.DataFrame(metrics["regression"]["metriques_par_modele"])
    st.dataframe(frame[REG_LABELS.keys()].rename(columns=REG_LABELS).round(3), hide_index=True, width="stretch")
    data = prediction_export("regression")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.11, row_heights=[.68, .32])
    for name, column, color in [("Observé", "retro_prb_ul_t_plus_5", "cyan"), ("XGBoost", "prevision_xgboost", "purple"),
                                ("Persistance", "prevision_persistance", "muted")]:
        fig.add_scatter(x=data.rang_cible, y=data[column], name=name, mode="lines",
                        line=dict(color=COLORS[color], width=1.6), row=1, col=1)
    fig.add_scatter(x=data.rang_cible, y=data.retro_residu, mode="markers", name="Résidu",
                    marker=dict(color=[COLORS["orange"] if value else COLORS["blue"] for value in data.retro_pic],
                                size=5), row=2, col=1)
    fig.update_yaxes(title_text="PRB UL", row=1, col=1)
    fig.update_yaxes(title_text="Résidu", row=2, col=1)
    fig.update_xaxes(title_text="Rang cible à t+5", row=2, col=1)
    chart(styled(fig, 460), "eval_reg_series")
    st.caption("Les points orange du panneau inférieur correspondent aux hauts relevés observés.")


def render():
    heading("Scientific Evaluation", "Protocole, performances finales, écarts et limites scientifiques.", "Test chronologique réservé")
    metrics = final_metrics()
    protocol = metrics["protocole"]
    tabs = st.tabs(["Protocole", "Classification", "Régression", "Validation–test", "Figures et comptes rendus"])
    with tabs[0]:
        cls, event, reg = primary_metrics()
        section("Résultats historiques du test réservé")
        cards([("F1-score", percent(cls["f1"]), "Classification", "cyan"),
               ("Exactitude équilibrée", percent(cls["balanced_accuracy"]), "Classification", "blue"),
               ("ROC-AUC", number(cls["roc_auc"], 3), "Score XGBoost", "purple"),
               ("Épisodes anticipés", f'{event["episodes_anticipes"]}/{event["episodes_eligibles"]}', "Débuts éligibles", "green"),
               ("Gain de MAE", percent(reg["gain_mae_vs_persistance_pct"] / 100), "Face à la persistance", "cyan"),
               ("Avance médiane", f'{number(event["delai_median_s"])} s', "Épisodes anticipés", "purple")])
        st.caption(f"{event['fausses_alertes']} fausses alertes par origine · "
                   f"{event['incidents_fausse_alerte']} incidents de fausse alerte · "
                   f"{event['episodes_manques']} épisodes manqués · biais sur les pics {number(reg['biais_pics'], 1)} en unité source.")
        section("Chaîne expérimentale")
        st.html('<div class="noc-pipeline"><div class="noc-node"><strong>Trace OAI-KPM</strong><small>Un UE</small></div>'
                '<div class="noc-node"><strong>→ Découpage temporel</strong><small>Trois blocs</small></div>'
                '<div class="noc-node"><strong>→ Variables causales</strong><small>21 relevés, 23 variables</small></div>'
                '<div class="noc-node"><strong>→ Validation interne</strong><small>Trois blocs croissants</small></div>'
                '<div class="noc-node"><strong>→ Modèles verrouillés</strong><small>XGBoost et références</small></div>'
                '<div class="noc-node"><strong>→ Test réservé</strong><small>Évaluation finale</small></div></div>')
        split = read_json("results/phase02/temporal_split.json")
        labels = {"train": "Entraînement", "validation": "Validation", "test": "Test réservé"}
        section("Séparation chronologique · relevés bruts")
        fig = go.Figure()
        for key, color in zip(labels, ("blue", "purple", "green")):
            values = split[key]
            fig.add_bar(x=[values["effectif_brut"]], y=["Trace"], orientation="h", name=labels[key],
                        marker_color=COLORS[color], text=f'{values["effectif_brut"]} relevés', textposition="inside",
                        textfont_color="#0B1120",
                        customdata=[[values["premier_rang_inclus"], values["dernier_rang_inclus"]]],
                        hovertemplate="%{fullData.name} · rangs %{customdata[0]}–%{customdata[1]}<extra></extra>")
        fig.update_layout(barmode="stack", margin=dict(l=16, t=36, r=16, b=20))
        fig.update_yaxes(visible=False)
        chart(styled(fig, 130, x="Rang temporel brut"), "eval_split")
        st.dataframe(pd.DataFrame([{
            "Bloc": labels[key], "Relevés bruts": values["effectif_brut"], "Origines de classification": values["effectif_exporte"],
            "Origines de régression": values["effectif_brut"] - values["origines_sans_historique_commun"]
            - values["origines_purgees_fin_bloc"],
        } for key, values in split.items()]), width="stretch", hide_index=True)
        st.caption(f"Les origines de classification sont sous {number(protocol['seuil_radio'])} PRB UL. "
                   f"Seuil du score {number(protocol['seuil_decision'], 2)} · horizon {protocol['horizon_releves']} relevés. "
                   "Les cibles traversant une frontière sont purgées.")
        section("Limitations et perspectives")
        st.write("Trace courte, UE unique et observations dépendantes dans le temps. Les unités physiques de plusieurs KPI "
                 "restent à confirmer. Les scores sont non recalibrés et la régression sous-estime certains pics. "
                 "Les recommandations sont des pistes d’inspection. Leur efficacité et leur généralisation nécessitent des "
                 "traces indépendantes et un protocole d’intervention. Le prototype fonctionne en local, hors déploiement O-RAN.")
    with tabs[1]:
        show_classification(metrics)
    with tabs[2]:
        show_regression(metrics)
    with tabs[3]:
        data = read_csv("results/phase04/validation_test_comparison.csv")
        domain = st.selectbox("Famille de métriques", list(data.domaine.unique()))
        subset = data.loc[data.domaine.eq(domain)].rename(columns={"modele": "Modèle", "metrique": "Métrique",
             "validation": "Validation", "test": "Test", "ecart_test_moins_validation": "Test − validation"})
        st.dataframe(subset.drop(columns="domaine").round(4), width="stretch", hide_index=True, height=340)
        st.caption("Les écarts sont affichés avec leur signe. Un gain en exactitude et une hausse d’erreur ont des sens opposés.")
    with tabs[4]:
        selection = st.selectbox("Phase scientifique", list(REPORTS))
        report, path = REPORTS[selection]
        st.download_button("Télécharger le compte rendu", data=artifact(report).read_bytes(),
                           file_name=artifact(report).name, mime="text/markdown")
        directory = ROOT / path
        items = sorted(directory.rglob("*.png"))
        if items:
            figure = st.selectbox("Figure", items, format_func=lambda p: p.relative_to(directory).as_posix())
            if figure is not None:
                st.image(str(figure), width="stretch")
                st.download_button("Télécharger la figure PNG", figure.read_bytes(), file_name=figure.name, mime="image/png")
