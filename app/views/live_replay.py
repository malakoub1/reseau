"""Supervision historique progressive, isolée par session Streamlit."""

from collections import Counter
import json

import pandas as pd
import streamlit as st

from app.components.layout import STATE_COLORS, cards, heading, number, section
from app.components.replay_frame import render_frame
from app.services.data_loader import ROOT, final_metrics, measures, prediction_export, read_json
from app.services.replay_service import SPEEDS, ReplaySession
from models.decision_engine import DecisionEngine

SCENARIOS = {
    967: "967 · Alerte préventive", 973: "973 · Forte utilisation observée",
    974: "974 · Surveillance normale", 1083: "1083 · Vigilance",
}


def decisions_table(decisions):
    return pd.DataFrame([{
        "Rang": item.rang_origine, "Horodatage UTC": item.timestamp_origine or "Indisponible",
        "État": item.etat, "PRB UL": number(item.prb_ul_actuels) if item.prb_ul_actuels is not None else "Indisponible",
        "Score": number(item.classification.prediction, 3) if item.classification else (
            "Non applicable" if item.statut_classifieur == "non_applicable" else "Indisponible"),
        "Prévision à t+5": number(item.regression.prediction, 1) if item.regression else "Indisponible",
        "Incident": item.incident_id or "Sans incident", "Justification": item.justification,
        "Recommandations": " ".join(item.recommandations),
    } for item in decisions])


def show_journal(items):
    if not items:
        return
    a, b = st.columns([1, 1.1])
    query = a.text_input("Rechercher · rang, état ou incident", key="replay_query").strip().casefold()
    states = b.multiselect("Filtrer par état", list(STATE_COLORS), key="replay_states")
    kept = [item for item in items if (not states or item.etat in states)
            and (not query or query in f"{item.rang_origine} {item.etat} {item.incident_id or ''}".casefold())]
    if not kept:
        st.info("Aucune décision ne correspond à ces filtres.")
    else:
        display = decisions_table(kept)
        st.dataframe(display, width="stretch", hide_index=True, height=245)
        detail = st.selectbox("Détail d’une décision", [None, *[item.rang_origine for item in kept]],
                              format_func=lambda rank: "Choisir un rang" if rank is None else str(rank))
        if detail is not None:
            chosen = next(item for item in kept if item.rang_origine == detail)
            st.write(chosen.justification)
            for action in chosen.recommandations:
                st.markdown(f"- {action}")
    export = pd.DataFrame([{
        **{key: value for key, value in item.to_dict().items() if key not in {"classification", "regression", "recommandations"}},
        "classification_json": json.dumps(item.to_dict()["classification"], ensure_ascii=False),
        "regression_json": json.dumps(item.to_dict()["regression"], ensure_ascii=False),
        "recommandations_json": json.dumps(item.recommandations, ensure_ascii=False),
    } for item in items])
    st.download_button("Exporter le journal courant", export.to_csv(index=False),
                       file_name="ai-winet_journal_replay.csv", mime="text/csv")


def show_incidents(source):
    if not source:
        st.info("Aucun incident opérationnel ouvert ou clos dans cette session.")
        return
    st.dataframe(pd.DataFrame([{
        "Incident": row.identifiant, "Début UTC": row.debut_utc, "Rang initial": row.premier_rang,
        "Dernier rang d’alerte": row.dernier_rang, "Alertes": row.nombre_alertes,
        "Statut": "Ouvert" if row.cloture_rang is None else "Clos",
    } for row in reversed(source)]), width="stretch", hide_index=True)
    st.caption("Une notification par incident opérationnel. Les faux positifs sont évalués séparément.")


def show_outcomes(frame, results):
    st.caption("Cibles et erreurs dévoilées après observation du relevé à t+5.")
    ready = {item["rang_origine"]: item for item in results["regression"]}
    binary = {item["rang_origine"]: item for item in results["classification"]}
    rows = []
    for decision in reversed(frame.journal):
        rank = decision.rang_origine
        regression = ready.get(rank)
        cls = binary.get(rank)
        pending = "Hors de la trace" if decision.rang_cible_planifie > frame.last else "En attente"
        rows.append({
            "Rang d’origine": rank,
            "PRB UL observés à t+5": number(regression["retro_prb_ul_t_plus_5"]) if regression else pending,
            "Résidu XGBoost": number(regression["retro_residu"], 1) if regression and decision.regression else (
                "Indisponible" if decision.regression is None else pending),
            "Résultat de classification": cls["retro_type_resultat"] if cls and decision.classification else {
                "non_applicable": "Non applicable", "indisponible": "Indisponible",
            }.get(decision.statut_classifieur, pending),
        })
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, height=240)
    tail = [item.rang_origine for item in frame.journal if item.rang_cible_planifie > frame.last]
    if tail:
        st.info(f"Origines {min(tail)} à {max(tail)} · prévisions disponibles, cibles hors de la trace.")


def show_summary(frame):
    counts = Counter(decision.etat for decision in frame.journal)
    section("Bilan de la session")
    cards([("Décisions", frame.count, "Relevés traités", "cyan"),
           ("Notifications", sum(d.nouvelle_notification for d in frame.journal), "Ouvertures d’incident", "purple"),
           ("Origines hors de la trace", sum(d.rang_cible_planifie > frame.last for d in frame.journal),
            "Cibles après le dernier relevé", "orange")])
    st.write(" · ".join(f"{counts[state]} {state.lower()}" for state in STATE_COLORS))
    st.caption("Les incidents de fausse alerte sont évalués séparément dans Scientific Evaluation.")


def render():
    heading("Live Replay", "Historical Live Replay — Relecture de données expérimentales",
            "Supervision historique · hors ligne")
    protocol = final_metrics()["protocole"]
    data = measures()
    if "replay_session" not in st.session_state:
        first, last = protocol["rang_debut_inclus"], protocol["rang_fin_inclus"]
        cadence = read_json("results/phase02/temporal_split.json")["test"]["pas_median_s"]
        st.session_state.replay_session = ReplaySession(DecisionEngine.load(ROOT / "models"), first, last, cadence)
    session = st.session_state.replay_session
    controls = st.columns([1, 1, 1.12, 1.17, .75], vertical_alignment="bottom")
    play = "Démarrer" if not session.count else "Reprendre"
    controls[0].button(play, key="replay_play", type="primary", width="stretch",
                       disabled=session.running or session.finished, on_click=session.resume)
    controls[1].button("Mettre en pause", key="replay_pause", width="stretch",
                       disabled=not session.running, on_click=session.pause)
    controls[2].button("Avancer d’un relevé", key="replay_step", width="stretch",
                       disabled=session.running or session.finished,
                       on_click=session.step, args=(data,))
    controls[3].button("Réinitialiser", key="replay_reset", width="stretch", on_click=session.reset)
    if "replay_speed" not in st.session_state:
        st.session_state.replay_speed = session.speed
    speed = controls[4].selectbox("Vitesse", SPEEDS, format_func=lambda rate: f"{rate}×", key="replay_speed")
    session.set_speed(speed)
    with st.expander("Repères de démonstration"):
        a, b = st.columns([2, 1])
        target = a.selectbox("Origine du scénario", list(SCENARIOS), format_func=SCENARIOS.get)
        if b.button("Rejouer jusqu’au repère", width="stretch"):
            session.seek(data, target)
            st.rerun()
        st.caption("Le moteur reconstruit décisions et incidents depuis le rang initial, en pause au repère.")

    @st.fragment(run_every=.2 if session.running else None)
    def panel():
        was_running = session.running
        session.tick(data)
        if was_running and session.finished:
            st.rerun()
        frame = session.snapshot(data)
        outcomes = {task: session.engine.revealed_outcomes(prediction_export(task).to_dict(orient="records"))
                    for task in ("classification", "regression")} if frame.count else {}
        render_frame(frame)
        if not frame.count:
            return
        if frame.count == frame.total:
            show_summary(frame)
        journal, notifications, retrospective = st.tabs(["Journal des décisions", "Incidents et notifications",
                                                           "Résultats dévoilés"])
        with journal:
            show_journal(frame.journal)
        with notifications:
            show_incidents(frame.incidents)
        with retrospective:
            show_outcomes(frame, outcomes)

    panel()
