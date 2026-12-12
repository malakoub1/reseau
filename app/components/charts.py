"""Graphiques Plotly avec conventions visuelles et temporelles communes."""

import plotly.graph_objects as go
import streamlit as st

from app.components.layout import COLORS

LABELS = {
    "prb_ul": "PRB UL", "prb_dl": "PRB DL", "throughput_ul": "Débit UL",
    "throughput_dl": "Débit DL", "volume_ul": "Volume UL", "volume_dl": "Volume DL",
    "delay_dl": "Délai RLC DL",
}
SERIES_COLORS = dict(zip(LABELS, [COLORS[c] for c in
                                 ("cyan", "blue", "purple", "green", "orange", "yellow", "red")]))


def styled(fig, height=320, x=None, y=None, legend=True):
    fig.update_layout(
        template="plotly_dark", height=height, margin=dict(l=49, r=22, t=30, b=45),
        paper_bgcolor="#111B2D", plot_bgcolor="#111B2D", font=dict(color="#e0eaf8", size=13),
        hoverlabel=dict(bgcolor="#172033", font_color="#F8FAFC"), showlegend=legend,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(size=12)),
        xaxis_title=x, yaxis_title=y,
    )
    fig.update_xaxes(gridcolor="#293c54", zerolinecolor="#435972", automargin=True)
    fig.update_yaxes(gridcolor="#293c54", zerolinecolor="#435972", automargin=True)
    return fig


def chart(fig, key):
    st.plotly_chart(fig, width="stretch", key=key,
                    config={"displaylogo": False, "scrollZoom": True, "responsive": True})


def history_chart(frame, forecast=None, origin_rank=None, horizon=None, threshold=None, height=307,
                  title_x="Rang temporel"):
    """Une prévision ponctuelle est un marqueur sans liaison à l’historique."""
    fig = go.Figure()
    fig.add_scatter(x=frame.index.to_list(), y=frame["prb_ul"], mode="lines", name="PRB UL observés",
                    line=dict(color=COLORS["cyan"], width=2), fill="tozeroy", fillcolor="rgba(56,189,248,.08)")
    if threshold is not None:
        fig.add_hline(y=threshold, line_dash="dash", line_color=COLORS["orange"],
                      annotation_text="Seuil radio", annotation_position="top left")
    if origin_rank is not None:
        fig.add_vline(x=origin_rank, line_dash="dot", line_color=COLORS["muted"])
    if forecast is not None:
        fig.add_scatter(x=[origin_rank + horizon], y=[forecast], mode="markers", name=f"Prévision à t+{horizon}",
                        marker=dict(color=COLORS["purple"], size=13, symbol="diamond",
                                    line=dict(color="#E9D5FF", width=1.4)))
    return styled(fig, height, x=title_x, y="PRB UL · unité source")


def contribution_chart(contributions, scale):
    order = list(reversed(contributions))
    values = [row["contribution"] for row in order]
    fig = go.Figure(go.Bar(x=values, y=[row["libelle"] for row in order], orientation="h",
                          marker_color=[COLORS["green"] if value >= 0 else COLORS["red"] for value in values],
                          hovertemplate="%{y}<br>%{x:+.3f}<extra></extra>"))
    fig.update_yaxes(automargin=True)
    return styled(fig, 250, x=scale, legend=False)
