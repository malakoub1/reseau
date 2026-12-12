"""Aide à la décision causale AI-WiNet, indépendante de toute interface."""

from dataclasses import asdict, dataclass, replace
import json
import math
from numbers import Integral
from pathlib import Path

import numpy as np
import pandas as pd

from .explainability import LockedExplainer
from .phase03_features import METRICS, build_features


NORMAL = "SURVEILLANCE NORMALE"
WATCH = "VIGILANCE"
ALERT = "ALERTE PRÉVENTIVE"
HIGH = "FORTE UTILISATION OBSERVÉE"
UNAVAILABLE = "INDISPONIBLE"

RECOMMENDATIONS = {
    NORMAL: ("Maintenir la surveillance habituelle.", "Poursuivre la collecte des KPI.",
             "Aucune intervention immédiate proposée."),
    WATCH: ("Renforcer temporairement la surveillance.", "Examiner l’évolution récente de la charge UL.",
            "Contrôler les indicateurs de débit et de délai."),
    ALERT: ("Inspecter les ressources radio UL.", "Examiner la demande de trafic et sa variabilité.",
            "Vérifier les indicateurs QoS disponibles.",
            "Envisager une adaptation sous réserve de connaître les capacités et contraintes du réseau."),
    HIGH: ("Examiner les ressources radio effectivement disponibles.", "Vérifier les performances réseau.",
           "Inspecter les files d’attente si les mesures sont accessibles.",
           "Étudier une éventuelle adaptation de la politique RRM."),
    UNAVAILABLE: ("Vérifier la collecte des mesures et la disponibilité des modèles.",),
}


@dataclass(frozen=True)
class Policy:
    version: str
    seuil_radio: float
    seuil_decision: float
    horizon_releves: int
    historique_releves: int
    cadence_min_s_exclue: float
    cadence_max_s_exclue: float
    regroupement: str


@dataclass(frozen=True)
class Contribution:
    variable: str
    libelle: str
    valeur: float
    contribution: float
    effet: str


@dataclass(frozen=True)
class Forecast:
    prediction: float
    valeur_base: float
    sortie_additive: float
    echelle: str
    contributions: tuple[Contribution, ...]


@dataclass(frozen=True)
class Decision:
    identifiant: str
    rang_origine: int
    timestamp_origine: str | None
    prb_ul_actuels: float | None
    rang_cible_planifie: int
    etat: str
    justification: str
    recommandations: tuple[str, ...]
    version_politique: str
    statut_classifieur: str
    classification: Forecast | None
    regression: Forecast | None
    explication_adaptative: str | None
    incident_id: str | None = None
    nouvelle_notification: bool = False

    def to_dict(self):
        """Sérialiser les données disponibles à la décision."""
        return asdict(self)


@dataclass(frozen=True)
class Incident:
    identifiant: str
    premier_rang: int
    dernier_rang: int
    debut_utc: str
    derniere_alerte_utc: str
    nombre_alertes: int
    version_politique: str
    cloture_rang: int | None = None
    motif_cloture: str | None = None

    def to_dict(self):
        return {**asdict(self), "statut": "ouvert" if self.cloture_rang is None else "clos"}


def operational_state(current, score, forecast, policy):
    """Appliquer la priorité charge observée, alerte, vigilance, puis normal."""
    if not math.isfinite(current) or forecast is None or not math.isfinite(forecast):
        return UNAVAILABLE
    if current >= policy.seuil_radio:
        return HIGH
    if score is None or not math.isfinite(score) or not 0 <= score <= 1:
        return UNAVAILABLE
    if score >= policy.seuil_decision:
        return ALERT
    if forecast >= policy.seuil_radio:
        return WATCH
    return NORMAL


def _running_forecast(explainer, observation):
    local = explainer.explain(observation)
    contributions = tuple(
        Contribution(**item, effet=("augmente" if item["contribution"] > 0 else
                                    "diminue" if item["contribution"] < 0 else "ne modifie pas"))
        for item in local["principales_contributions"]
    )
    forecast = Forecast(local["prediction"], local["valeur_base"], local["sortie_additive"],
                        local["echelle"], contributions)
    if not all(math.isfinite(value) for value in (forecast.prediction, forecast.valeur_base,
                                                 forecast.sortie_additive)) or not all(
        math.isfinite(item.valeur) and math.isfinite(item.contribution) for item in contributions
    ):
        raise ValueError("L’inférence ou son explication contient une valeur non finie.")
    return forecast


def _adaptive(forecast):
    """Choisir une piste d’inspection, avec le sens de l’attribution locale."""
    for item in forecast.contributions:
        if item.contribution == 0:
            continue
        name = item.variable
        if name.startswith("throughput_ul"):
            advice = "Comparer ce signal aux mesures disponibles de demande de trafic montant."
        elif name.startswith(("prb_ul_slope", "prb_ul_delta")):
            advice = "Repérer les changements récents de PRB UL dans la série."
        elif name.startswith("prb_ul_std"):
            advice = "Examiner la variabilité des PRB UL sur la fenêtre indiquée."
        elif name.startswith("delay_dl"):
            advice = "Vérifier le délai RLC DL sur la fenêtre indiquée."
        elif "_lag_" in name:
            advice = "Comparer la charge actuelle au relevé historique signalé."
        else:
            continue
        explanation = (f"{item.libelle} {item.effet} la sortie du modèle "
                       f"({item.contribution:+.3g} {forecast.echelle}).")
        return advice, explanation
    return None, None


class DecisionEngine:
    """Une instance conserve le journal et l’incident ouvert d’un seul replay."""

    def __init__(self, policy, columns, explainers, model_errors):
        self.policy = policy
        self._columns = columns
        self._explainers = explainers
        self._model_errors = model_errors
        self.reset()

    @classmethod
    def load(cls, models_dir=None):
        """Charger la politique versionnée et les modèles locaux vérifiés."""
        folder = Path(models_dir) if models_dir is not None else Path(__file__).resolve().parent
        policy = Policy(**json.loads((folder / "decision_policy.json").read_text(encoding="utf-8")))
        metadata = json.loads((folder / "model_metadata.json").read_text(encoding="utf-8"))
        specs = metadata["modeles"]
        columns = specs["classification"]["variables_ordonnees"]
        if (policy.seuil_radio, policy.seuil_decision, policy.horizon_releves, policy.historique_releves) != (
            metadata["seuil_radio"], specs["classification"]["seuil_decision"],
            metadata["horizon_releves"], metadata["historique_minimum_commun_releves_origine_incluse"]
        ) or columns != specs["regression"]["variables_ordonnees"]:
            raise ValueError("La politique ne correspond pas aux métadonnées des modèles verrouillés.")
        explainers, errors = {}, {}
        for task in ("classification", "regression"):
            try:
                explainers[task] = LockedExplainer(task, folder)
            except Exception as error:
                errors[task] = type(error).__name__
        return cls(policy, columns, explainers, errors)

    def reset(self):
        """Effacer le journal, les incidents et l’horloge de l’instance."""
        self._journal = []
        self._incidents = []
        self._observed_rank = None
        self._observed_ranks = set()
        self._last_timestamp = None
        self._ue = None

    def journal(self):
        """Renvoyer les décisions immuables dans l’ordre du replay."""
        return tuple(self._journal)

    def incidents(self):
        """Renvoyer les incidents opérationnels, avec l’incident ouvert éventuel."""
        return tuple(self._incidents)

    def _history(self, history):
        required = {"timestamp", "elapsed_seconds", *METRICS}
        allowed = required | {"register", "ue_id"}
        if not history.columns.is_unique or not set(history).issubset(allowed):
            raise ValueError("Colonnes non autorisées dans l’historique des mesures.")
        if not required.issubset(history):
            raise ValueError("Mesures ou repères temporels manquants.")
        if len(history) < self.policy.historique_releves:
            raise ValueError(f"Historique insuffisant · {self.policy.historique_releves} relevés requis.")
        window = history.tail(self.policy.historique_releves).reset_index(drop=True).copy()
        numeric = ["elapsed_seconds", *METRICS]
        window[numeric] = window[numeric].apply(pd.to_numeric, errors="raise")
        if not np.isfinite(window[numeric].to_numpy()).all():
            raise ValueError("Mesures numériques manquantes ou non finies.")
        timestamps = pd.to_datetime(window["timestamp"], utc=True, format="mixed", errors="raise")
        deltas = timestamps.diff().dt.total_seconds().iloc[1:].to_numpy()
        if timestamps.isna().any() or not np.all(
            (deltas > self.policy.cadence_min_s_exclue) & (deltas < self.policy.cadence_max_s_exclue)
        ) or not np.allclose(deltas, np.diff(window["elapsed_seconds"]), atol=1e-6, rtol=0):
            raise ValueError("Horodatages incohérents ou cadence incompatible avec la trace.")
        ue = window["ue_id"].iloc[-1] if "ue_id" in window else None
        if "ue_id" in window and (window["ue_id"].isna().any() or window["ue_id"].nunique() != 1
                                 or (self._ue is not None and ue != self._ue)):
            raise ValueError("Une session de replay doit conserver un UE unique.")
        return window, timestamps, ue

    def _record(self, decision):
        active = self._incidents[-1] if self._incidents and self._incidents[-1].cloture_rang is None else None
        adjacent = active is not None and decision.rang_origine == active.dernier_rang + 1
        if active and (decision.etat != ALERT or not adjacent):
            self._incidents[-1] = replace(active, cloture_rang=decision.rang_origine,
                                         motif_cloture="saut_de_rang" if not adjacent else "changement_etat")
            active = None
        if decision.etat == ALERT:
            if active is None:
                active = Incident(f"INC-{decision.identifiant}", decision.rang_origine, decision.rang_origine,
                                  decision.timestamp_origine, decision.timestamp_origine, 1, self.policy.version)
                self._incidents.append(active)
                decision = replace(decision, nouvelle_notification=True)
            else:
                active = replace(active, dernier_rang=decision.rang_origine,
                                 derniere_alerte_utc=decision.timestamp_origine, nombre_alertes=active.nombre_alertes + 1)
                self._incidents[-1] = active
            decision = replace(decision, incident_id=active.identifiant)
        self._journal.append(decision)
        return decision

    def decide(self, history: pd.DataFrame, *, origin_rank: int) -> Decision:
        """Décider au dernier relevé. Le rang externe doit avancer à chaque appel."""
        if isinstance(origin_rank, bool) or not isinstance(origin_rank, Integral) or origin_rank < 0:
            raise ValueError("Le rang d’origine doit être un entier positif ou nul.")
        rank = int(origin_rank)
        if self._journal and rank <= self._journal[-1].rang_origine:
            raise ValueError("Le rang doit avancer. Réinitialiser le moteur avant un nouveau replay.")
        timestamp, current = None, None
        classification, regression = None, None
        status = "indisponible"
        adaptive_reason = None
        recommendations = ()
        try:
            window, timestamps, ue = self._history(history)
            observed_at = timestamps.iloc[-1]
            if self._last_timestamp is not None and observed_at <= self._last_timestamp:
                raise ValueError("L’horodatage d’origine doit avancer entre deux décisions.")
            first_rank = rank - len(window) + 1
            if self._observed_rank is not None and self._observed_rank >= first_rank:
                previous = timestamps.iloc[self._observed_rank - first_rank]
                if previous != self._last_timestamp:
                    raise ValueError("L’historique chevauchant diffère de l’horodatage précédemment observé.")
            timestamp = observed_at.isoformat()
            current = float(window["prb_ul"].iloc[-1])
            self._observed_rank, self._last_timestamp, self._ue = rank, observed_at, ue
            self._observed_ranks.update(range(first_rank, rank + 1))
            observation = build_features(window, self._columns).iloc[-1].to_dict()
            if not all(math.isfinite(value) for value in observation.values()):
                raise ValueError("Variables causales non finies.")
            status = "non_applicable" if current >= self.policy.seuil_radio else "indisponible"
            if "regression" in self._model_errors:
                raise RuntimeError(f"Régresseur indisponible ({self._model_errors['regression']}).")
            regression = _running_forecast(self._explainers["regression"], observation)
            if status != "non_applicable":
                if "classification" in self._model_errors:
                    raise RuntimeError(f"Classifieur indisponible ({self._model_errors['classification']}).")
                classification = _running_forecast(self._explainers["classification"], observation)
                status = "applicable"
            score = classification.prediction if classification else None
            state = operational_state(current, score, regression.prediction, self.policy)
            if state == UNAVAILABLE:
                raise ValueError("Sortie de modèle incompatible avec la politique.")
            reason = {
                NORMAL: "Charge actuelle, score du classifieur et prévision ponctuelle sous leurs seuils.",
                WATCH: "Vigilance issue de la prévision à t+5. Le score du classifieur est sous son seuil.",
                ALERT: "Le score atteint le seuil pour un événement dans les cinq prochains relevés.",
                HIGH: "Les PRB UL observés atteignent le seuil relatif. Le classifieur est hors périmètre.",
            }[state]
            if state != NORMAL:
                action, adaptive_reason = _adaptive(classification if state == ALERT else regression)
                recommendations = (action,) if action else ()
        except Exception as error:
            state = UNAVAILABLE
            reason = f"{type(error).__name__} · {error}"
            status = status if status == "non_applicable" else "indisponible"
            classification, regression = None, None
        decision = Decision(
            f"{self.policy.version}-{rank}", rank, timestamp, current, rank + self.policy.horizon_releves,
            state, reason, RECOMMENDATIONS[state] + recommendations, self.policy.version, status,
            classification, regression, adaptive_reason,
        )
        return self._record(decision)

    def revealed_outcomes(self, records):
        """Dévoiler séparément les résultats d’un export quand t+h est observé.

        Cette fonction ne change jamais l’état du moteur ni ses incidents.
        Une source rétrospective doit utiliser les rangs bruts du replay.
        """
        if self._observed_rank is None:
            return []
        logged = {decision.rang_origine for decision in self._journal if decision.timestamp_origine is not None}
        return [
            {key: (None if pd.isna(value) else value) for key, value in record.items()
             if key == "rang_origine" or key.startswith("retro_") or key == "audit_disponible_a_partir_utc"}
            for record in records
            if record["rang_origine"] in logged
            and record["rang_origine"] + self.policy.horizon_releves in self._observed_ranks
        ]
