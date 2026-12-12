"""Transformations causales et métriques événementielles d’AI-WiNet."""

import re

import numpy as np
import pandas as pd


METRICS = ("prb_dl", "prb_ul", "volume_dl", "volume_ul",
           "delay_dl", "throughput_dl", "throughput_ul")
FEATURE_PATTERN = re.compile(
    "(" + "|".join(METRICS) + r")_(lag|mean|std|min|max|median|delta|slope)_(\d+)"
)


def build_features(frame, names):
    """Calculer les entrées dans l’ordre demandé, à partir d’un historique contigu.

    Fournir les observations en ordre chronologique, jusqu’au relevé courant
    inclus. Les premières lignes sans historique suffisant restent manquantes.
    Les pentes utilisent le temps écoulé en secondes de l’historique fourni.
    """
    values = {}
    for name in names:
        if name in METRICS:
            values[name] = frame[name]
            continue
        match = FEATURE_PATTERN.fullmatch(name)
        if match is None:
            raise ValueError(f"Variable temporelle inconnue · {name}")
        metric, method, width_text = match.groups()
        width = int(width_text)
        signal = frame[metric]
        if method == "lag":
            values[name] = signal.shift(width)
        elif method == "delta":
            values[name] = signal.diff(width)
        elif method == "slope":
            duration = frame["elapsed_seconds"].diff(width)
            values[name] = signal.diff(width).div(duration.where(duration.gt(0)))
        else:
            window = signal.rolling(width, min_periods=width)
            values[name] = getattr(window, method)()
    return pd.DataFrame(values, index=frame.index)


def episode_table(ul, start, stop, threshold):
    """Repérer les suites contiguës au seuil et les débuts censurés."""
    high = ul[start:stop] >= threshold
    starts = np.flatnonzero(high & ~np.r_[False, high[:-1]])
    ends = np.flatnonzero(high & ~np.r_[high[1:], False])
    censored = (starts == 0) & (start > 0) & (ul[max(0, start - 1)] >= threshold)
    return pd.DataFrame({"debut": starts + start, "fin": ends + start,
                         "debut_censure": censored})


def episode_scores(origins, prediction, episodes, elapsed, horizon):
    """Attribuer les alertes à charge basse à leur premier début futur.

    Une avance par épisode est calculée entre la première alerte utile
    et le premier haut relevé. Un incident faux regroupe uniquement
    les faux positifs consécutifs en rang chronologique original.
    """
    starts = episodes.loc[~episodes["debut_censure"], "debut"].to_numpy(dtype=int)
    candidate = np.searchsorted(starts, origins, side="right")
    next_start = np.r_[starts, np.iinfo(np.int64).max][candidate]
    eligible = next_start <= origins + horizon
    hits = eligible & prediction
    matches = pd.DataFrame({"episode": next_start[hits], "origine": origins[hits]})
    earliest = matches.groupby("episode")["origine"].min()
    leads = elapsed[earliest.index.to_numpy(dtype=int)] - elapsed[earliest.to_numpy(dtype=int)]
    possible = len(np.unique(next_start[eligible]))
    false_ranks = origins[~eligible & prediction]
    return {
        "episodes_eligibles": possible, "episodes_anticipes": len(leads),
        "episodes_manques": possible - len(leads),
        "rappel_episode": len(leads) / possible if possible else np.nan,
        "delai_median_s": float(np.median(leads)) if len(leads) else np.nan,
        "delai_min_s": float(leads.min()) if len(leads) else np.nan,
        "delai_max_s": float(leads.max()) if len(leads) else np.nan,
        "fausses_alertes": len(false_ranks),
        "incidents_fausse_alerte": int(bool(len(false_ranks)) + np.count_nonzero(np.diff(false_ranks) > 1)),
    }, earliest.rename("origine").reset_index().assign(delai_s=leads)
