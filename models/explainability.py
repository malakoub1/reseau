"""Explications TreeSHAP des modèles verrouillés d’AI-WiNet."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from xgboost import DMatrix


LABELS = {
    "prb_ul": "PRB UL actuels",
    "prb_ul_lag_5": "PRB UL retard 5",
    "prb_ul_mean_5": "Moyenne PRB UL sur 5",
    "prb_ul_delta_1": "Variation PRB UL sur 1",
    "prb_ul_std_10": "Écart-type PRB UL sur 10",
    "throughput_ul": "Débit UL actuel",
    "prb_dl": "PRB DL actuels",
    "delay_dl": "Délai RLC DL actuel",
    "throughput_dl": "Débit DL actuel",
    "prb_ul_lag_1": "PRB UL retard 1",
    "prb_ul_lag_3": "PRB UL retard 3",
    "prb_ul_lag_10": "PRB UL retard 10",
    "prb_ul_lag_20": "PRB UL retard 20",
    "prb_ul_mean_10": "Moyenne PRB UL sur 10",
    "prb_ul_mean_20": "Moyenne PRB UL sur 20",
    "prb_ul_std_20": "Écart-type PRB UL sur 20",
    "prb_ul_max_10": "Maximum PRB UL sur 10",
    "prb_ul_slope_5": "Pente PRB UL sur 5",
    "throughput_ul_std_10": "Écart-type débit UL sur 10",
    "throughput_dl_mean_10": "Moyenne débit DL sur 10",
    "delay_dl_median_10": "Médiane délai RLC DL sur 10",
    "prb_dl_mean_10": "Moyenne PRB DL sur 10",
    "volume_dl_mean_10": "Moyenne volume DL sur 10",
}


@dataclass
class TreeExplanation:
    """Une ligne par origine, sur l’échelle additive du modèle."""

    values: pd.DataFrame
    contributions: pd.DataFrame
    base: np.ndarray
    margin: np.ndarray
    prediction: np.ndarray


class LockedExplainer:
    """Charger un seul modèle local vérifié et expliquer ses sorties."""

    def __init__(self, task, models_dir=None):
        if task not in ("classification", "regression"):
            raise ValueError("La tâche doit être classification ou regression.")
        folder = Path(models_dir) if models_dir is not None else Path(__file__).resolve().parent
        metadata = json.loads((folder / "model_metadata.json").read_text(encoding="utf-8"))
        spec = metadata["modeles"][task]
        path = folder / spec["fichier"]
        self.sha256 = sha256(path.read_bytes()).hexdigest()
        if self.sha256 != spec["sha256"]:
            raise ValueError("L’empreinte du modèle diffère du verrouillage de phase 03.")
        self.task = task
        self.columns = list(spec["variables_ordonnees"])
        self.model = joblib.load(path)
        if list(self.model.feature_names_in_) != self.columns or set(self.columns) != set(LABELS):
            raise ValueError("Le schéma du booster, des métadonnées ou des libellés est incohérent.")
        self.threshold = spec.get("seuil_decision")
        self.radio_threshold = metadata["seuil_radio"]
        self.scale = "log-odds" if task == "classification" else "unité source PRB UL"

    def explain_batch(self, rows):
        """Accepter exactement les 23 variables finies, dans un ordre quelconque."""
        if not rows.columns.is_unique or set(rows.columns) != set(self.columns):
            raise ValueError("Fournir uniquement les 23 entrées du modèle, sans colonnes d’audit.")
        values = rows.loc[:, self.columns].apply(pd.to_numeric, errors="raise")
        if values.empty or not np.isfinite(values.to_numpy()).all():
            raise ValueError("Fournir au moins une observation avec un historique complet et fini.")
        if self.task == "classification" and values["prb_ul"].ge(self.radio_threshold).any():
            raise ValueError("Le classifieur phase 04 s’applique aux origines sous le seuil radio.")
        matrix = DMatrix(values, feature_names=self.columns, nthread=1)
        booster = self.model.get_booster()
        additive = booster.predict(matrix, pred_contribs=True, approx_contribs=False)
        margin = booster.predict(matrix, output_margin=True)
        prediction = (self.model.predict_proba(values)[:, 1] if self.task == "classification"
                      else self.model.predict(values))
        return TreeExplanation(
            values, pd.DataFrame(additive[:, :-1], index=values.index, columns=self.columns),
            additive[:, -1], margin, prediction,
        )

    def explain(self, observation):
        """Expliquer une observation et renvoyer un résultat sérialisable en JSON."""
        batch = self.explain_batch(pd.DataFrame([dict(observation)]))
        row = batch.contributions.iloc[0]
        contributions = [
            {"variable": name, "libelle": LABELS[name], "valeur": float(batch.values.iloc[0][name]),
             "contribution": float(row[name])}
            for name in self.columns
        ]
        prediction = float(batch.prediction[0])
        payload = {
            "tache": self.task, "echelle": self.scale, "valeur_base": float(batch.base[0]),
            "sortie_additive": float(batch.margin[0]), "prediction": prediction,
            "contributions": contributions,
            "principales_contributions": sorted(
                contributions, key=lambda item: abs(item["contribution"]), reverse=True)[:5],
        }
        if self.task == "classification":
            payload.update(seuil_decision=self.threshold, alerte=prediction >= self.threshold)
        return payload
