"""Inférence à une origine et état réel des artefacts déployés."""

import streamlit as st

from app.services.data_loader import ROOT, read_json
from models.decision_engine import DecisionEngine
from models.explainability import LockedExplainer
from models.phase03_features import build_features


@st.cache_resource(show_spinner=False)
def _explainer(task, fingerprint, revision):
    model = LockedExplainer(task, ROOT / "models")
    if model.sha256 != fingerprint:
        raise ValueError("Le modèle diffère du manifeste verrouillé.")
    return model


def get_explainer(task):
    manifest = read_json("results/phase04/final_model_manifest.json")
    spec = manifest["modeles"][task]
    info = (ROOT / spec["chemin"]).stat()
    return _explainer(task, spec["sha256_apres"], (info.st_size, info.st_mtime_ns))


def model_health():
    outcome = {}
    for task in ("classification", "regression"):
        try:
            get_explainer(task)
        except Exception as error:
            outcome[task] = str(error)
        else:
            outcome[task] = None
    return outcome


def decision_at(data, rank):
    """Évaluer un instant isolé avec le moteur partagé par le replay."""
    engine = DecisionEngine.load(ROOT / "models")
    return engine.decide(data.iloc[max(0, rank + 1 - engine.policy.historique_releves):rank + 1],
                         origin_rank=rank)


def explain_at(data, rank, task):
    model = get_explainer(task)
    history_length = read_json("models/model_metadata.json")["historique_minimum_commun_releves_origine_incluse"]
    history = data.iloc[rank + 1 - history_length:rank + 1]
    if len(history) != history_length:
        raise ValueError("Historique insuffisant pour cette origine.")
    if task == "classification" and history.iloc[-1]["prb_ul"] >= model.radio_threshold:
        return None
    observation = build_features(history, model.columns).iloc[-1]
    return model.explain(observation)
