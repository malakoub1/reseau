"""Trace la fenêtre du rang 969 à partir des exports validés."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd


report = Path(__file__).resolve().parents[1]
repo = report.parents[1]
trace = pd.read_csv(repo / "data/OAI_KPM_clean.csv")
predictions = pd.read_csv(repo / "results/phase04/regression_test_predictions.csv").set_index("rang_origine")
protocole = json.loads((repo / "results/phase04/final_metrics.json").read_text(encoding="utf-8"))["protocole"]

origin = 969
horizon = protocole["horizon_releves"]
threshold = protocole["seuil_radio"]
target = origin + horizon
observed = trace.loc[origin:target, "prb_ul"]
forecast = predictions.at[origin, "prevision_xgboost"]
crossing = observed.iloc[1:].ge(threshold).idxmax()
assert crossing == 973 and observed[crossing] == 10582 and observed[target] == 7078

night = "#17233c"
indigo = "#3e419b"
ochre = "#8a5010"
pastel = "#ebedf8"


def integer(value):
    return f"{value:,.0f}".replace(",", "\u202f")


fig, ax = plt.subplots(figsize=(8.9, 3.85), layout="constrained")
ax.set_axisbelow(True)
ax.grid(axis="y", color="#dce1eb", linewidth=.7)
future = ax.axvspan(origin + .5, target + .27, color=pastel, lw=0, label="Observations futures rétrospectives")
limit = ax.axhline(threshold, color=ochre, linestyle="--", label=f"Seuil radio · {integer(threshold)}")
ax.axvline(origin, color="#818da6", linestyle=":", linewidth=1)
series, = ax.plot(observed.index, observed, color=night, marker="o", markersize=4, label="PRB UL observés")
ax.scatter(origin, observed[origin], facecolor="white", edgecolor=night, s=36, zorder=4)
ax.scatter(crossing, observed[crossing], color=ochre, s=28, zorder=4)
point = ax.scatter(target, forecast, marker="D", color=indigo, s=42, label="Prévision ponctuelle à t+5", zorder=4)

for xy, offset, label, color in (
    ((crossing, observed[crossing]), (-20, 12), f"{integer(observed[crossing])} · franchissement", ochre),
    ((target, observed[target]), (-64, 20), f"{integer(observed[target])} observés", night),
    ((target, forecast), (-64, -13), f"{integer(forecast)} prévus", indigo),
):
    ax.annotate(label, xy, xytext=offset, textcoords="offset points", color=color,
                ha="right", va="center", fontsize=9,
                arrowprops={"arrowstyle": "-", "color": color, "shrinkA": 3, "shrinkB": 3})

ax.set(xlim=(origin - .30, target + .27), ylim=(5975, 11500), ylabel="PRB UL (unité source)")
ax.set_xticks(observed.index, [f"{origin}\nt · origine"] + [f"{origin+i}\nt+{i}" for i in range(1, horizon + 1)])
ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: integer(value)))
ax.spines[["top", "right"]].set_visible(False)
ax.legend(handles=[future, limit, series, point], ncol=2, loc="upper left",
          bbox_to_anchor=(0, -.21), frameon=False, fontsize=8.5)
fig.savefig(report / "figures/scientifiques/cas-969.pdf", metadata={"Title": "AI-WiNet – Fenêtre rétrospective du rang 969"})
