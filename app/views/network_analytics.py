"""Exploration interactive des indicateurs de la trace OAI-KPM."""

from html import escape

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from app.components.charts import LABELS, SERIES_COLORS, chart, styled
from app.components.layout import COLORS, cards, heading, number, section
from app.services.data_loader import final_metrics, measures


def render():
    heading("Network Analytics", "Explorez les mesures OAI-KPM par intervalle, direction et KPI.", "Exploration historique")
    full = measures()
    threshold = final_metrics()["protocole"]["seuil_radio"]
    first, second, third = st.columns([1.8, .8, 1.45])
    selected = first.slider("Intervalle · rangs inclus", 0, len(full) - 1, (0, len(full) - 1), key="analytics_range")
    direction = second.selectbox("Direction", ["UL et DL", "UL", "DL"], key="analytics_direction")
    options = [key for key in LABELS if direction == "UL et DL" or key.endswith(direction.lower())]
    columns = third.multiselect("KPI affichés", options, default=options[:2], format_func=LABELS.get,
                                key=f"analytics_metrics_{direction}")
    data = full.iloc[selected[0]:selected[1] + 1]
    if not columns:
        st.info("Sélectionnez au moins un KPI.")
        return
    names = ", ".join(LABELS[key] for key in columns)
    st.html(f'<div class="noc-filter-summary"><strong>{len(data)} relevés</strong> · rangs '
            f'{selected[0]}–{selected[1]} · {data.timestamp.iloc[0]:%H:%M:%S}–{data.timestamp.iloc[-1]:%H:%M:%S} UTC'
            f'<br><strong>{escape(direction)}</strong> · {escape(names)} · unité source</div>')
    with st.expander("Lire les abréviations"):
        st.write("**UL** · sens montant. **DL** · sens descendant. **PRB** · blocs physiques de ressources radio. "
                 "**RLC** · couche de contrôle de liaison radio. L’horodatage situe le relevé dans le temps.")
    tabs = st.tabs(["Séries temporelles", "Distributions", "Corrélations", "Statistiques"])
    with tabs[0]:
        ctl, threshold_ctl = st.columns([1, 1])
        width = ctl.select_slider("Moyenne mobile · relevés", options=[0, 5, 10, 20, 30], value=0,
                                  format_func=lambda n: str(n) if n else "Désactivée")
        highlight = threshold_ctl.checkbox("Marquer les hauts relevés UL", value=True)
        fig = make_subplots(rows=len(columns), cols=1, shared_xaxes=True, vertical_spacing=.045)
        for i, key in enumerate(columns, 1):
            fig.add_scatter(x=data["elapsed_seconds"], y=data[key], mode="lines", name=LABELS[key],
                            line=dict(color=SERIES_COLORS[key], width=1.5), row=i, col=1)
            fig.update_yaxes(title_text=LABELS[key], row=i, col=1)
            if width:
                fig.add_scatter(x=data["elapsed_seconds"], y=data[key].rolling(width, min_periods=width).mean(),
                                name=f"Moy. {LABELS[key]}", mode="lines",
                                line=dict(color=SERIES_COLORS[key], dash="dot", width=2), row=i, col=1)
            if highlight and key == "prb_ul":
                high = data.loc[data.prb_ul >= threshold]
                fig.add_hline(y=threshold, line_dash="dash", line_color=COLORS["orange"], row=i, col=1)
                fig.add_scatter(x=high.elapsed_seconds, y=high.prb_ul, mode="markers",
                                name="Au seuil ou au-dessus", marker=dict(color=COLORS["orange"], size=4), row=i, col=1)
        fig.update_xaxes(title_text="Temps écoulé (s)", row=len(columns), col=1)
        chart(styled(fig, max(320, len(columns) * 155)), "analytics_series")
    with tabs[1]:
        key = st.selectbox("Indicateur de distribution", columns, format_func=LABELS.get)
        left, right = st.columns(2)
        with left:
            chart(styled(go.Figure(go.Histogram(x=data[key], marker_color=SERIES_COLORS[key])),
                         x=f"{LABELS[key]} · unité source", y="Effectif", legend=False), "analytics_hist")
        with right:
            chart(styled(go.Figure(go.Box(x=data[key], marker_color=SERIES_COLORS[key], boxpoints="outliers")),
                         x=f"{LABELS[key]} · unité source", legend=False), "analytics_box")
    with tabs[2]:
        left, right = st.columns([1, 1])
        with left:
            method = st.selectbox("Corrélation", ["Pearson", "Spearman"])
            matrix = data[columns].corr(method=method.lower()).rename(index=LABELS, columns=LABELS)
            fig = go.Figure(go.Heatmap(z=matrix, x=matrix.columns, y=matrix.index, zmin=-1, zmax=1,
                colorscale=[[0, "#DC2626"], [.5, "#263449"], [1, "#38BDF8"]],
                texttemplate="%{z:.2f}", colorbar=dict(title="Coefficient")))
            chart(styled(fig, 340), "analytics_correlation")
        with right:
            section("PRB UL et débit UL")
            fig = go.Figure(go.Scattergl(x=data.prb_ul, y=data.throughput_ul, mode="markers",
                                      marker=dict(color=COLORS["purple"], size=6, opacity=.62)))
            chart(styled(fig, 340, x="PRB UL · unité source", y="Débit UL · unité source"), "analytics_scatter")
        relation = data[["prb_ul", "throughput_ul"]].corr(method=method.lower()).iloc[0, 1]
        if relation == relation:
            st.caption(f"Sur cet intervalle, l’association PRB UL–débit UL vaut {number(relation, 3)} ({method}). "
                       "Le coefficient décrit ces observations et ne suffit pas à établir une causalité.")
        else:
            st.caption("Le coefficient PRB UL–débit UL est indéfini sur cette sélection.")
    with tabs[3]:
        stats = data[columns].describe().T.rename(index=LABELS).rename(columns={
            "count": "Effectif", "mean": "Moyenne", "std": "Écart-type", "min": "Minimum",
            "25%": "Q1", "50%": "Médiane", "75%": "Q3", "max": "Maximum"})
        stats["IQR"] = stats["Q3"] - stats["Q1"]
        focus = columns[0]
        summary = stats.loc[LABELS[focus]]
        cards([("Médiane", number(summary["Médiane"], 2), LABELS[focus], "cyan"),
               ("Écart interquartile", number(summary["IQR"], 2), LABELS[focus], "purple"),
               ("Effectif", number(summary["Effectif"]), "Relevés du KPI sélectionné", "green")])
        st.dataframe(stats[["Effectif", "Médiane", "Q1", "Q3", "IQR", "Moyenne", "Écart-type", "Minimum", "Maximum"]]
                     .round(3), width="stretch")
        st.caption(f"Pour {LABELS[focus]}, la moitié centrale des observations est comprise entre "
                   f"{number(summary['Q1'], 2)} et {number(summary['Q3'], 2)} en unité source.")
    st.download_button("Télécharger la sélection CSV",
                       data=data[["timestamp", "elapsed_seconds", *columns]].to_csv(index_label="rang_origine"),
                       file_name="ai-winet_selection_kpm.csv", mime="text/csv")
