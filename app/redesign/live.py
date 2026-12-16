"""Présentation atomique d’un instantané de la supervision historique."""

from collections import Counter
from html import escape
from math import isfinite

import plotly.graph_objects as go
import streamlit as st

from app.components.replay_frame import _plotly_bundle
from app.redesign.theme import (ASSETS, COLORS, INK, PLOT_CONFIG, header, metrics_html, number,
                                observed, plot_style, radio_threshold)
from app.services.data_loader import ROOT, final_metrics, measures, prediction_export, read_json
from app.services.replay_service import SPEEDS, ReplaySession
from app.views.live_replay import SCENARIOS
from models.decision_engine import ALERT, HIGH, NORMAL, UNAVAILABLE, WATCH, DecisionEngine


STATES = {
    NORMAL: ("Surveillance normale", "normal"), WATCH: ("Vigilance", "watch"),
    ALERT: ("Alerte préventive", "alert"), HIGH: ("Forte utilisation observée", "high"),
    UNAVAILABLE: ("Indisponible", "unavailable"),
}
ICONS = {
    "play": "M5 3l10 6-10 6z", "pause": "M6 3v12m6-12v12", "step": "M4 3l8 6-8 6zM14 3v12",
    "reset": "M3 8a6 6 0 1 1 1.5 5.4M3 3v5h5",
}


@st.cache_resource(show_spinner=False)
def component():
    return st.components.v2.component("aiwinet_workspace_live", html='<div data-ai-live-root></div>',
                                      js=(ASSETS / "live.js").read_text(encoding="utf-8"), isolate_styles=False)


def button(command, label, *, icon=None, primary=False, disabled=False):
    glyph = (f'<svg viewBox="0 0 18 18" aria-hidden="true" fill="none" stroke="currentColor" '
             f'stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[icon]}"/></svg>'
             if icon else "")
    return (f'<button type="button" data-action="{command}" class="{"ai-primary" if primary else ""}"'
            f'{" disabled" if disabled else ""}>{glyph}{escape(label)}</button>')


def controls(frame, speed):
    finished = frame.count == frame.total
    play = button("toggle", "Pause" if frame.running else "Lecture", icon="pause" if frame.running else "play",
                  primary=True, disabled=finished)
    step = button("step", "Un relevé", icon="step", disabled=frame.running or finished)
    reset = button("reset", "Réinitialiser", icon="reset", disabled=not frame.count)
    speeds = "".join(f'<option value="{rate}"{" selected" if rate == speed else ""}>{rate}×</option>' for rate in SPEEDS)
    ranks = "".join(f'<option value="{rank}">{escape(SCENARIOS[rank].split(" · ", 1)[1])} · {rank}</option>'
                    for rank in sorted(SCENARIOS, key=lambda n: (n != 974, n != 1083, n)))
    return (f'<div class="ai-live-controls"><div class="ai-actions">{play}{step}{reset}'
            f'<label class="ai-select">Vitesse <select data-action="speed">{speeds}</select></label></div>'
            f'<div class="ai-shortcuts"><label class="ai-select">Repères '
            f'<select data-action="seek"><option value="">Choisir une situation</option>{ranks}</select></label></div></div>')


def progress(frame):
    current = frame.current
    status = "Terminé" if frame.count == frame.total else "En lecture" if frame.running else "En pause" if current else "Prêt"
    rank_time = ""
    if current:
        time = f" · {escape(current.timestamp_origine[11:19])} UTC" if current.timestamp_origine else ""
        rank_time = f" · Rang {current.rang_origine}{time}"
    return (f'<div class="ai-progress"><span>{status} · {frame.count}/{frame.total} relevés{rank_time}</span>'
            f'<progress aria-label="Progression du replay" max="{frame.total}" value="{frame.count}"></progress></div>')


def indicators(frame):
    current = frame.current
    cls = current.classification if current else None
    reg = current.regression if current else None
    score = number(cls.prediction, 3) if cls else (
        "Non applicable" if current and current.statut_classifieur == "non_applicable" else
        "Indisponible" if current else "—")
    score_note = "Score non recalibré" if cls else "Origine au seuil ou au-dessus" if score == "Non applicable" else ""
    actual = current.prb_ul_actuels if current else None
    title, color = STATES[current.etat] if current else ("En attente", "unavailable")
    limit = number(frame.threshold)
    cards = metrics_html([
        ("PRB UL observés", number(actual) if current else "—", f"Seuil relatif · {limit}"),
        (f"Prévision à t+{frame.horizon}", number(reg.prediction, 1) if reg else "Indisponible" if current else "—",
         f"Dans {frame.horizon} relevés · unité source"),
        ("Score du classifieur", score, score_note),
    ])
    state = (f'<div class="ai-metric"><dt>État opérationnel</dt><dd class="ai-status {color}">'
             f'<span class="ai-dot"></span>{title}</dd></div>')
    return cards.replace("--items:3", "--items:4").replace("</dl>", state + "</dl>")


def live_plot(frame):
    current = frame.current
    ranks, values = zip(*frame.history)
    origin = current.rang_origine
    figure = go.Figure(observed(ranks, values, "Historique observé"))
    if isfinite(values[-1]):
        figure.add_scatter(x=[origin], y=[values[-1]], name="Relevé courant", mode="markers",
                           marker=dict(color=INK, size=8, line=dict(color="white", width=1)),
                           hovertemplate="Rang %{x}<br>%{y:,.0f}<extra>Relevé courant</extra>")
    if current.regression:
        figure.add_scatter(x=[current.rang_cible_planifie], y=[current.regression.prediction], mode="markers",
                           name=f"Prévision à t+{frame.horizon}",
                           marker=dict(color=COLORS["forecast"], size=12, symbol="diamond", line=dict(color="white", width=1)),
                           hovertemplate="Rang cible %{x}<br>%{y:,.1f}<extra>Prévision</extra>")
    radio_threshold(figure, frame.threshold)
    figure.add_vline(x=origin, line_dash="dot", line_color="#a09ba8", line_width=1)
    plot_style(figure, height=253, x="Rang du relevé", y="PRB UL")
    figure.update_layout(margin=dict(l=49, r=17, t=14, b=39), dragmode="zoom")
    figure.update_xaxes(range=[ranks[0] - .5, origin + frame.horizon + 1], tickformat="d")
    return figure


def advice(current, notice):
    if current is None:
        return '<aside class="ai-advice"><h2>Inspection recommandée</h2><p>En attente du premier relevé.</p></aside>'
    return (f'<aside class="ai-advice"><h2>Inspection recommandée</h2>'
            f'<p class="ai-advice-primary">{escape(current.recommandations[0])}</p>'
            f'<p class="ai-reason">{escape(current.justification)}</p>'
            f'{button("explain", "Pourquoi cette prédiction ?", disabled=not (current.regression or current.classification))}'
            f'{button("advice", "Toutes les recommandations") if len(current.recommandations) > 1 else ""}'
            f'{notice}<p class="ai-meta">Recommandations non exécutées.</p></aside>')


def dialog(title, body):
    return (f'<div class="ai-dialog-header"><h2 id="ai-detail-title">{escape(title)}</h2>'
            f'<button type="button" data-action="close" aria-label="Fermer le panneau">Fermer</button></div>{body}')


def explain(current, horizon):
    classifier = current.etat == ALERT and current.classification is not None
    forecast = current.classification if classifier else current.regression
    if not forecast:
        return dialog("Explication indisponible", "<p>Le modèle n’a pas produit de prévision à ce rang.</p>")
    label = (f'Score du classifieur · {number(forecast.prediction, 3)}' if classifier else
             f'Prévision à t+{horizon} · {number(forecast.prediction, 1)} PRB UL')
    maximum = max((abs(row.contribution) for row in forecast.contributions), default=0) or 1
    bars = "".join(
        f'<div class="ai-shap-row"><span>{escape(row.libelle)}</span><div class="ai-shap-track" aria-hidden="true">'
        f'<span class="{"negative" if row.contribution < 0 else ""}" style="--size:{abs(row.contribution) / maximum * 50:.4f}%"></span></div>'
        f'<span class="ai-shap-value">{"+" if row.contribution > 0 else ""}{number(row.contribution, 3)}</span></div>'
        for row in forecast.contributions)
    scale = f"{forecast.echelle} · score non recalibré" if classifier else forecast.echelle
    body = (f'<p><strong>{label}</strong> · Rang {current.rang_origine}</p>'
            f'<p class="ai-meta">Cinq principales contributions TreeSHAP · {escape(scale)}</p>'
            f'<div class="ai-shap">{bars}</div>'
            '<p class="ai-meta">Les contributions positives augmentent la sortie du modèle. '
            'Les contributions négatives la diminuent.</p>')
    return dialog("Pourquoi cette prédiction ?", body)


def recommendation_details(item):
    items = "".join(f"<li>{escape(action)}</li>" for action in item.recommandations)
    context = f"<p>{escape(item.explication_adaptative)}</p>" if item.explication_adaptative else ""
    return f"<ul>{items}</ul>{context}<p class=\"ai-meta\">Recommandations non exécutées.</p>"


def incidents_dialog(frame):
    rows = "".join(f'<tr><td>{escape(row.identifiant)}</td><td>{row.premier_rang}</td><td>{row.nombre_alertes}</td>'
                   f'<td>{"Ouvert" if row.cloture_rang is None else "Clos"}</td></tr>' for row in reversed(frame.incidents))
    body = ('<p>Une notification à l’ouverture de chaque incident.</p><div class="ai-session-details">'
            '<table class="ai-table"><thead><tr><th>Incident</th><th>Rang initial</th><th>Alertes</th>'
            f'<th>Statut</th></tr></thead><tbody>{rows}</tbody></table></div>' if rows else
            '<p>Aucun incident ouvert dans cette session.</p>')
    return dialog("Historique des incidents", body)


def journal_dialog(frame, engine, rank=None):
    item = next((row for row in frame.journal if row.rang_origine == rank), frame.current)
    if item is None:
        return dialog("Journal des décisions", "<p>Avancez d’un relevé pour obtenir la première décision.</p>")
    options = "".join(f'<option value="{row.rang_origine}"{" selected" if row == item else ""}>'
                      f'{row.rang_origine} · {STATES[row.etat][0]}</option>' for row in reversed(frame.journal))
    regression = next((row for row in engine.revealed_outcomes(prediction_export("regression").to_dict("records"))
                       if row["rang_origine"] == item.rang_origine), None)
    classification = next((row for row in engine.revealed_outcomes(prediction_export("classification").to_dict("records"))
                           if row["rang_origine"] == item.rang_origine), None)
    pending = "Hors de la trace" if item.rang_cible_planifie > frame.last else "En attente"
    retrospective = number(regression["retro_prb_ul_t_plus_5"]) if regression else pending
    names = {"VP": "Vrai positif", "FP": "Faux positif", "VN": "Vrai négatif", "FN": "Faux négatif"}
    result = (names.get(classification["retro_type_resultat"], "Indisponible") if classification and item.classification else
              {"non_applicable": "Non applicable", "indisponible": "Indisponible"}.get(item.statut_classifieur, pending))
    residual = number(regression["retro_residu"], 1) if regression and item.regression else (
        "Indisponible" if not item.regression else pending)
    rows = [("PRB UL observés", number(item.prb_ul_actuels)),
            ("Prévision à t+5", number(item.regression.prediction, 1) if item.regression else "Indisponible"),
            ("PRB UL au rang cible", retrospective), ("Résidu (prévision − observation)", residual),
            ("Résultat de classification", result)]
    counts = Counter(row.etat for row in frame.journal)
    summary = ""
    if frame.count == frame.total:
        summary = '<p class="ai-meta">' + " · ".join(f"{counts[state]} {label.lower()}"
                                                     for state, (label, _) in STATES.items()) + '</p>'
    body = (f'<p>{frame.count} décisions · {len(frame.incidents)} notifications</p>{summary}'
            f'<label class="ai-select">Décision <select data-action="journal-rank">{options}</select></label>'
            f'<p>{escape(item.justification)}</p><table class="ai-table"><tbody>'
            + "".join(f'<tr><th scope="row">{label}</th><td>{escape(value)}</td></tr>' for label, value in rows)
            + f'</tbody></table><p class="ai-meta">Rang cible {item.rang_cible_planifie}. Le résultat est '
            'dévoilé après observation du rang cible.</p>' + recommendation_details(item))
    return dialog("Journal des décisions", body)


def frame_payload(frame, speed, *, panel=None, panel_rank=None, engine=None, notice_ranks=()):
    current = frame.current
    rank = current.rang_origine if current else ""
    alerts = tuple(notice_ranks) or ((rank,) if current and current.nouvelle_notification else ())
    notice = ('<p class="ai-notice" role="status">' + " · ".join(
              f"Nouvel incident au rang {r}" for r in alerts) + '</p>') if alerts else ""
    chart = ('<div data-ai-plot></div>' if current else
             '<div class="ai-plot-empty">Lancez la lecture ou choisissez un repère.</div>')
    main = (f'<section class="ai-live" data-rank="{rank}" data-count="{frame.count}" '
            f'data-state="{escape(current.etat) if current else ""}">{controls(frame, speed)}{progress(frame)}'
            f'{indicators(frame)}<div class="ai-live-body"><div class="ai-live-chart"><h2>Activité radio UL</h2>'
            '<div class="ai-chart-caption"><span><i class="ai-legend-key"></i>Historique observé</span>'
            '<span><i class="ai-legend-key dot"></i>Relevé courant</span>'
            f'<span><i class="ai-legend-key forecast"></i>Prévision à t+{frame.horizon}</span></div>{chart}</div>'
            f'{advice(current, notice)}</div><div class="ai-live-footer">'
            f'{button("journal", f"Journal · {frame.count}", disabled=not frame.count)}'
            f'{button("incidents", f"Incidents · {len(frame.incidents)}")} '
            f'<span class="ai-meta">Test réservé · rangs {frame.first}–{frame.last} · unité source</span></div></section>')
    content = ""
    if panel == "explain" and current:
        content = explain(current, frame.horizon)
    elif panel == "advice" and current:
        content = dialog("Recommandations d’inspection", recommendation_details(current))
    elif panel == "incidents":
        content = incidents_dialog(frame)
    elif panel == "journal":
        content = journal_dialog(frame, engine, panel_rank)
    return {"html": main, "plot": live_plot(frame).to_json() if current else None,
            "dialog": content, "config": PLOT_CONFIG}


def apply_action(session, data, action):
    """Appliquer une action de présentation sans dupliquer la politique du moteur."""
    command, _, value = action.partition(":")
    if command == "toggle":
        session.pause() if session.running else session.resume()
    elif command == "step" and not session.running:
        session.step(data)
    elif command == "reset":
        session.reset()
    elif command == "speed" and value in map(str, SPEEDS):
        session.set_speed(int(value))
    elif command == "seek" and value in map(str, SCENARIOS):
        session.seek(data, int(value))
    elif command in {"advice", "explain", "incidents", "journal"}:
        session.pause()
        st.session_state.ai_panel = command
        st.session_state.ai_panel_rank = None
    elif command == "journal-rank" and value.isdecimal():
        st.session_state.ai_panel_rank = int(value)
    elif command == "close":
        st.session_state.ai_panel = None


def render():
    header("Live Intelligence", "Observations, prévisions et recommandations sur la trace historique.")
    data = measures()
    if "redesign_replay" not in st.session_state:
        spec = final_metrics()["protocole"]
        cadence = read_json("results/phase02/temporal_split.json")["test"]["pas_median_s"]
        st.session_state.redesign_replay = ReplaySession(DecisionEngine.load(ROOT / "models"),
            spec["rang_debut_inclus"], spec["rang_fin_inclus"], cadence)
    session = st.session_state.redesign_replay
    scheduled = session.running

    def on_action():
        action = st.session_state.ai_live_component.action
        if isinstance(action, str):
            apply_action(session, data, action)

    @st.fragment(run_every=.2 if scheduled else None)
    def live_fragment():
        if session.running != scheduled:
            st.rerun()
        ticked = session.tick(data)
        if session.running != scheduled:
            st.rerun()
        frame = session.snapshot(data)
        payload = frame_payload(frame, session.speed, panel=st.session_state.get("ai_panel"),
                                panel_rank=st.session_state.get("ai_panel_rank"), engine=session.engine,
                                notice_ranks=[item.rang_origine for item in ticked if item.nouvelle_notification])
        if payload["plot"]:
            payload["plotly_url"] = st.runtime.get_instance().media_file_mgr.add(
                _plotly_bundle(), "application/javascript", "aiwinet_workspace_plotly", file_name="plotly.min.js")
        component()(key="ai_live_component", data=payload, on_action_change=on_action)

    live_fragment()
