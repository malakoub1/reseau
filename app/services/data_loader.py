"""Accès local aux données et artefacts scientifiques immuables."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "app" / "assets"
FINAL = "results/phase04"
XAI = "results/phase05"


class ArtifactError(RuntimeError):
    """Un artefact requis est illisible ou absent."""


def artifact(relative):
    path = ROOT / relative
    if not path.is_file():
        raise ArtifactError(f"Fichier requis introuvable · {relative}")
    return path


@st.cache_data(show_spinner=False)
def read_json(relative):
    try:
        return json.loads(artifact(relative).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ArtifactError(f"JSON illisible · {relative}") from error


@st.cache_data(show_spinner=False)
def read_csv(relative):
    try:
        return pd.read_csv(artifact(relative))
    except (OSError, ValueError) as error:
        raise ArtifactError(f"CSV illisible · {relative}") from error


@st.cache_data(show_spinner=False)
def measures():
    data = read_csv("data/OAI_KPM_clean.csv")
    data["timestamp"] = pd.to_datetime(data["timestamp"], utc=True, format="mixed")
    return data


@st.cache_data(show_spinner=False)
def prediction_export(task):
    return read_csv(f"{FINAL}/{task}_test_predictions.csv").set_index("rang_origine", drop=False)


def final_metrics():
    return read_json(f"{FINAL}/final_metrics.json")


def primary_metrics():
    metrics = final_metrics()
    classification = metrics["classification"]
    regression = metrics["regression"]
    name = classification["modele_principal"]
    return (
        next(row for row in classification["metriques_par_modele"] if row["modele"] == name),
        next(row for row in classification["evenements_par_modele"] if row["modele"] == name),
        next(row for row in regression["metriques_par_modele"] if row["modele"] == regression["modele_principal"]),
    )
