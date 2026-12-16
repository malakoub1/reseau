"""Vues de présentation, d’exploration et de résultats archivés."""

import plotly.graph_objects as go
import streamlit as st

from app.components.charts import LABELS
from app.redesign.theme import (ACCENT, COLORS, INK, chart, header, metrics_html,
                                number, observed, plot_style, radio_threshold, section)
from app.services.data_loader import final_metrics, measures, prediction_export, primary_metrics, read_csv


def percent(value):
    return f"{number(value, 1)} %"


def overview(live_page):
    cls, event, reg = primary_metrics()
    data = measures()
    protocol = final_metrics()["protocole"]
    test = data.iloc[protocol["rang_debut_inclus"]:protocol["rang_fin_inclus"] + 1]
    header("AI-WiNet", "Supervision prédictive des ressources radio 5G sur des mesures OAI-KPM.", branded=True)
    with st.container(key="ai_overview_action"):
        st.page_link(live_page, label="Ouvrir Live Intelligence", icon=":material/arrow_forward:", width="content")
    with st.container(key="ai_overview_metrics"):
        section("Performances sur le test réservé")
        st.html(metrics_html([
            ("F1-score", percent(100 * cls["f1"]), "Classification XGBoost"),
            ("Épisodes anticipés", f'{event["episodes_anticipes"]}/{event["episodes_eligibles"]}', "Débuts éligibles"),
            ("Réduction de MAE", percent(reg["gain_mae_vs_persistance_pct"]), "Face à la persistance"),
            ("Avance médiane", f'{number(event["delai_median_s"])} s', "Épisodes anticipés"),
        ]))
    with st.container(key="ai_plot_overview"):
        section("Activité radio montante", f"Bloc de test OAI-KPM · {number(len(test))} relevés")
        fig = go.Figure(observed(test.index, test.prb_ul, "PRB UL observés"))
        radio_threshold(fig, protocol["seuil_radio"])
        chart(plot_style(fig, height=272, x="Rang du relevé", y="PRB UL"), "ai_overview")
    st.html('<div class="ai-pipeline" aria-label="Chaîne de supervision">'
            '<span>Mesures KPM</span><span aria-hidden="true">→</span><span>XGBoost</span>'
            '<span aria-hidden="true">→</span><span>TreeSHAP</span><span aria-hidden="true">→</span>'
            '<span>Moteur de décision</span></div>')


def analytics():
    header("Network Analytics", "Explorez les mesures d’une trace expérimentale 5G.")
    data = measures()
    limits = (0, len(data) - 1)
    period, view, indicator = st.columns([1.5, 1.12, .8], vertical_alignment="top")
    with period:
        bounds = st.slider("Période · rangs inclus", *limits, limits, key="ai_analytics_range")
    with view:
        mode = st.segmented_control("Visualisation", ["Série temporelle", "Relation PRB–débit"],
                                    default="Série temporelle", selection_mode="single", key="ai_analytics_mode")
    sample = data.iloc[bounds[0]:bounds[1] + 1]
    range_text = f"{sample.timestamp.iloc[0]:%H:%M:%S}–{sample.timestamp.iloc[-1]:%H:%M:%S} UTC"
    if mode == "Relation PRB–débit":
        correlation(sample, range_text)
        return

    key = indicator.selectbox("Indicateur", list(LABELS), format_func=LABELS.get, key="ai_kpi")
    values = sample[key]
    st.html(metrics_html([
        ("Relevés", number(values.count()), range_text),
        ("Médiane", number(values.median(), 1), "Unité source"),
        ("Maximum", number(values.max(), 1), "Unité source"),
    ]))
    with st.container(key="ai_plot_analytics"):
        section(LABELS[key], "Mesures observées · unité source")
        trace = observed(sample.elapsed_seconds, values, LABELS[key])
        if len(sample) == 1:
            trace.mode = "markers"
        fig = go.Figure(trace)
        if key == "prb_ul":
            radio_threshold(fig, final_metrics()["protocole"]["seuil_radio"])
        chart(plot_style(fig, height=295, x="Temps écoulé (s)", y=LABELS[key]), "ai_analytics")


def correlation(sample, range_text):
    pairs = sample[["prb_ul", "throughput_ul"]].dropna()
    r = pairs.prb_ul.corr(pairs.throughput_ul) if len(pairs) > 1 and pairs.nunique().min() > 1 else None
    st.html(metrics_html([
        ("Corrélation de Pearson", number(r, 3) if r is not None else "Indéfinie", "Sur la sélection"),
        ("Paires de mesures", number(len(pairs)), range_text),
    ]))
    with st.container(key="ai_plot_correlation"):
        section("PRB UL et débit UL", "Mesures observées · unités source")
        fig = go.Figure(go.Scatter(x=pairs.prb_ul.to_list(), y=pairs.throughput_ul.to_list(), mode="markers",
                                  marker=dict(color=ACCENT, size=6, opacity=.52),
                                  hovertemplate="PRB UL %{x:,.0f}<br>Débit UL %{y:,.1f}<extra></extra>"))
        chart(plot_style(fig, height=305, x="PRB UL", y="Débit UL"), "ai_correlation")


def results():
    header("Results", "Performances finales sur le bloc chronologique réservé au test.")
    metrics = final_metrics()
    cls, event, reg = primary_metrics()
    classification, regression, explain = st.tabs(["Classification", "Régression", "TreeSHAP global"])
    with classification:
        show_classification(metrics["classification"], cls, event)
    with regression:
        show_regression(metrics["regression"], reg)
    with explain:
        show_global_shap()
    data = measures()
    minutes = (data.elapsed_seconds.iloc[-1] - data.elapsed_seconds.iloc[0]) / 60
    ue = data.ue_id.nunique()
    st.caption(f"Évaluation sur une trace expérimentale d’environ {number(minutes)} min, {ue} UE. "
               "Les gains mesurés sont prédictifs. L’efficacité des interventions réseau reste à valider.")


def show_classification(metrics, cls, event):
    trend = next(row for row in metrics["metriques_par_modele"] if row["modele"] == "Tendance")
    trend_event = next(row for row in metrics["evenements_par_modele"] if row["modele"] == trend["modele"])
    st.html(metrics_html([
        ("F1-score", percent(cls["f1"] * 100), "XGBoost"),
        ("Épisodes anticipés", f'{event["episodes_anticipes"]}/{event["episodes_eligibles"]}', "XGBoost"),
        ("Avance médiane", f'{number(event["delai_median_s"])} s', "Épisodes anticipés"),
        ("Fausses alertes", number(event["fausses_alertes"]),
         f'{event["incidents_fausse_alerte"]} incidents de fausse alerte'),
    ]))
    with st.container(key="ai_plot_classification"):
        section("XGBoost et tendance récente", "Comparaison du F1 et du rappel par épisode")
        fig = go.Figure()
        for name, row, episodes, color in [("XGBoost", cls, event, ACCENT),
                                           ("Tendance récente", trend, trend_event, COLORS["baseline"])]:
            values = [row["f1"], episodes["rappel_episode"]]
            fig.add_bar(y=["F1-score", "Épisodes anticipés"], x=values, name=name, orientation="h",
                        marker_color=color, text=[percent(100 * value) for value in values],
                        textposition="outside", cliponaxis=False, hovertemplate="%{text}<extra>%{fullData.name}</extra>")
        plot_style(fig, height=206, legend=True)
        fig.update_layout(margin=dict(l=135, r=26, t=39, b=35), bargap=.32)
        fig.update_xaxes(range=[0, 1.1], tickformat=".0%")
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart(fig, "ai_classification")
        st.html('<div class="ai-comparison"><table><thead><tr><th>Méthode</th><th>Épisodes</th>'
                '<th>Avance médiane</th><th>Fausses alertes</th></tr></thead><tbody>'
                + "".join(f'<tr><th>{label}</th><td>{row["episodes_anticipes"]}/{row["episodes_eligibles"]}</td>'
                          f'<td>{number(row["delai_median_s"])} s</td><td>{row["fausses_alertes"]}</td></tr>'
                          for label, row in [("XGBoost", event), ("Tendance récente", trend_event)])
                + '</tbody></table></div>')


def show_regression(metrics, reg):
    persistence = next(row for row in metrics["metriques_par_modele"] if row["modele"] == "Persistance")
    st.html(metrics_html([
        ("MAE XGBoost", number(reg["mae"], 1), "Unité source"),
        ("MAE persistance", number(persistence["mae"], 1), "Unité source"),
        ("Réduction de MAE", percent(reg["gain_mae_vs_persistance_pct"]), "Face à la persistance"),
    ]))
    data = prediction_export("regression")
    with st.container(key="ai_plot_regression"):
        section("Observations et prévisions", "Prévisions alignées au relevé cible à t+5")
        fig = go.Figure()
        for label, key, color in [("Observé", "retro_prb_ul_t_plus_5", INK), ("XGBoost", "prevision_xgboost", ACCENT)]:
            trace = observed(data.rang_cible, data[key], label, fill=False)
            trace.line.color = color
            fig.add_trace(trace)
        plot_style(fig, height=295, x="Rang du relevé cible", y="PRB UL", legend=True)
        fig.update_layout(margin_t=33)
        chart(fig, "ai_regression")
    st.caption(f'Biais de prévision sur les pics · {number(reg["biais_pics"], 1)} en unité source.')


def show_global_shap():
    option = st.segmented_control("Modèle", ["Classification", "Régression"], default="Classification",
                                  key="ai_global_model")
    task, scale = ("regression", "Unité source") if option == "Régression" else ("classification", "Log-odds")
    data = read_csv(f"results/phase05/{task}_feature_importance.csv")
    top = data.loc[data.bloc.eq("test")].nsmallest(5, "rang_importance").iloc[::-1]
    with st.container(key="ai_plot_shap"):
        section("Les cinq variables les plus influentes", "Moyenne des contributions absolues sur le test")
        fig = go.Figure(go.Bar(x=top.moyenne_shap_absolu.to_list(), y=top.libelle.to_list(),
                              marker_color=ACCENT, orientation="h", hovertemplate="%{x:.3f}<extra>%{y}</extra>"))
        plot_style(fig, height=305, x=scale)
        fig.update_yaxes(showgrid=False)
        chart(fig, "ai_global_shap")
