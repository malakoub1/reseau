"""Recoupe les valeurs du rapport avec les artefacts validés hors application."""

from collections import Counter
from hashlib import file_digest
import json
from math import exp, isclose
from pathlib import Path

import pandas as pd


report = Path(__file__).resolve().parents[1]
repo = report.parents[1]


def read_json(path):
    return json.loads((repo / path).read_text(encoding="utf-8"))


def read_csv(path):
    return pd.read_csv(repo / path)


def sha(path):
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


baseline = read_json("results/frontend_redesign/INTEGRITY_CHECKS.json")["before"]
assert len(baseline) == 470
assert all(sha(repo / name) == expected for name, expected in baseline.items())
v4 = repo / "report/V4"
previous = read_json("report/V4/controle/livraison.json")
assert sha(v4 / "AI-WiNet_Rapport_V4.pdf") == previous["pdf_sha256"]
assert sha(v4 / "AI-WiNet_Projet_LaTeX_V4.zip") == previous["zip_sha256"]
assert all(sha(png) == sha(v4 / "figures/application" / png.name)
           for png in (report / "figures/application").glob("*.png"))

trace = read_csv("data/OAI_KPM_clean.csv")
elapsed = trace.elapsed_seconds
assert (len(trace), trace.ue_id.nunique(), round(elapsed.iloc[-1]), round(elapsed.diff().median(), 6)) == (1138, 1, 1137, 1.0)
assert (int(trace.throughput_dl.eq(0).sum()), round(100 * trace.throughput_dl.eq(0).mean(), 1)) == (771, 67.8)
assert tuple(round(trace.prb_ul.corr(trace.throughput_ul, method=method), 3)
             for method in ("pearson", "spearman")) == (0.976, 0.990)
assert tuple(round(trace.prb_ul.autocorr(lag), 3) for lag in (1, 5)) == (0.781, 0.327)

split = read_json("results/phase02/temporal_split.json")
assert tuple(split[key]["effectif_brut"] for key in ("train", "validation", "test")) == (796, 171, 171)
model = read_json("models/model_metadata.json")
assert model["historique_minimum_commun_releves_origine_incluse"] == 21
assert all(len(info["variables_ordonnees"]) == 23 for info in model["modeles"].values())
assert trace.prb_ul.iloc[:796].quantile(.80) == model["seuil_radio"] == 8005

metrics = read_json("results/phase04/final_metrics.json")
protocole = metrics["protocole"]
assert (protocole["horizon_releves"], protocole["seuil_radio"], protocole["seuil_decision"]) == (5, 8005, .4)
classification = metrics["classification"]
regression = metrics["regression"]
clf = next(row for row in classification["metriques_par_modele"] if row["modele"] == classification["modele_principal"])
events = next(row for row in classification["evenements_par_modele"] if row["modele"] == classification["modele_principal"])
reg = next(row for row in regression["metriques_par_modele"] if row["modele"] == regression["modele_principal"])
reference = next(row for row in regression["metriques_par_modele"] if row["modele"] == regression["reference"])
assert (clf["n"], round(clf["f1"], 3), round(clf["balanced_accuracy"], 3)) == (123, .857, .841)
assert tuple(clf[key] for key in ("tn", "fp", "fn", "tp")) == (43, 7, 13, 60)
assert (events["episodes_anticipes"], events["episodes_eligibles"], events["incidents_fausse_alerte"]) == (21, 23, 5)
assert (round(100 * events["rappel_episode"], 1), round(events["delai_median_s"], 1), events["fausses_alertes"]) == (91.3, 3.0, 7)
assert (reg["n"], round(reg["mae"], 1), round(reference["mae"], 1), round(reg["r2"], 3)) == (166, 1019.7, 2314.3, .644)
assert (round(reg["gain_mae_vs_persistance_pct"], 1), round(reg["biais_pics"], 1)) == (55.9, -1406.6)

clf_series = read_csv("results/phase04/classification_test_predictions.csv").set_index("rang_origine")
reg_series = read_csv("results/phase04/regression_test_predictions.csv").set_index("rang_origine")
assert (len(clf_series), len(reg_series)) == (123, 166)
replay = read_json("results/phase06/decision_summary.json")
decisions = read_csv("results/phase06/decision_log.csv").set_index("rang_origine")
assert len(decisions) == replay["bloc"]["decisions"] == 171
assert Counter(decisions.etat) == Counter(replay["etats"]) == Counter({
    "SURVEILLANCE NORMALE": 55, "VIGILANCE": 1, "ALERTE PRÉVENTIVE": 67, "FORTE UTILISATION OBSERVÉE": 48,
})
assert replay["incidents_operationnels"]["notifications"] == int(decisions.nouvelle_notification.sum()) == 26

observed = trace.prb_ul.iloc[969:975].tolist()
assert observed == [7290, 7363, 6665, 7121, 10582, 7078]
case = clf_series.loc[969]
forecast = reg_series.loc[969]
assert (round(case.score_xgboost, 3), case.alerte_predite, case.retro_cible_reelle) == (.943, 1, 1)
assert (forecast.rang_cible, round(forecast.prevision_xgboost, 1), forecast.retro_prb_ul_t_plus_5) == (974, 6832.0, 7078)
assert isclose(decisions.at[969, "score_classifieur"], case.score_xgboost, abs_tol=5e-8)
assert isclose(decisions.at[969, "prevision_prb_ul_t_plus_5"], forecast.prevision_xgboost, abs_tol=.0005)
shap = json.loads(decisions.at[969, "classification_json"])
contributions = [row["contribution"] for row in shap["contributions"]]
assert [round(value, 3) for value in contributions] == [1.172, .760, .603, -.600, .438]
shap_table = read_csv("results/phase05/classification_shap_values.csv").set_index("rang_origine")
all_contributions = shap_table.filter(regex="^shap__").loc[969]
assert len(all_contributions) == 23
for row in shap["contributions"]:
    assert isclose(row["contribution"], all_contributions[f'shap__{row["variable"]}'], abs_tol=1e-6)
assert round(shap["valeur_base"] + all_contributions.sum(), 3) == round(shap["sortie_additive"], 3) == 2.812
assert round(1 / (1 + exp(-shap["sortie_additive"])), 3) == .943
max_future = int(trace.prb_ul.iloc[1007:1012].max())
false_alarm = clf_series.loc[1006]
assert (round(false_alarm.score_xgboost, 3), false_alarm.alerte_predite, false_alarm.retro_cible_reelle, max_future) == (.963, 1, 0, 7980)

result = {
    "empreintes_concordantes": len(baseline),
    "origines": {"trace": len(trace), "classification": len(clf_series), "regression": len(reg_series), "rejeu": len(decisions)},
    "classification": clf, "evenements": events, "regression": reg, "mae_persistance": reference["mae"],
    "etats": replay["etats"], "notifications": replay["incidents_operationnels"]["notifications"],
    "cas_969": {"observations": observed, "score": float(case.score_xgboost), "prevision": float(forecast.prevision_xgboost),
                "valeur_base": shap["valeur_base"], "sortie_additive": shap["sortie_additive"],
                "contributions_affichees": shap["contributions"][:5]},
    "rang_1006": {"score": float(false_alarm.score_xgboost), "maximum_futur": max_future},
}
(report / "controle/science.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("Exports scientifiques, empreintes et cas de rejeu vérifiés.")
