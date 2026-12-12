"""Contrôles du scheduler, de la causalité et de l’isolation Streamlit."""

from collections import Counter
import json
import unittest

import pandas as pd

from app.services.data_loader import ROOT
from app.services.replay_service import ReplaySession
from models.decision_engine import DecisionEngine


class ReplaySessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pd.read_csv(ROOT / "data/OAI_KPM_clean.csv")
        cls.expected = json.loads((ROOT / "results/phase06/decision_summary.json").read_text(encoding="utf-8"))
        cls.held = pd.read_csv(ROOT / "results/phase04/classification_test_predictions.csv")

    def setUp(self):
        self.session = ReplaySession(DecisionEngine.load(), 967, 1137)

    def test_pause_resume_and_exact_speed(self):
        self.session.resume(now=10)
        self.assertEqual([d.rang_origine for d in self.session.tick(self.data, now=10)], [967])
        self.assertEqual(self.session.tick(self.data, now=10), ())
        self.assertEqual(self.session.tick(self.data, now=10.9), ())
        for i, speed in enumerate((2, 5, 10, 1), 12):
            self.session.set_speed(speed, now=i)
            self.assertEqual(self.session.tick(self.data, now=i + .8 / speed), ())
            self.assertEqual(len(self.session.tick(self.data, now=i + 1 / speed)), 1)
        self.session.pause()
        self.assertEqual(self.session.tick(self.data, now=50), ())
        before = self.session.count
        self.session.resume(now=51)
        self.session.tick(self.data, now=51)
        self.assertEqual(self.session.count, before + 1)

    def test_complete_replay_and_notifications(self):
        self.session.set_speed(10)
        self.session.resume(now=0)
        now = 0
        while not self.session.finished:
            self.session.tick(self.data, now=now)
            now += .25
        decisions = self.session.engine.journal()
        self.assertEqual([d.rang_origine for d in decisions], list(range(967, 1138)))
        self.assertFalse(self.session.running)
        self.assertIsNone(self.session.step(self.data))
        self.assertEqual(self.session.tick(self.data, now=now + 10), ())
        states = Counter(d.etat for d in decisions)
        self.assertEqual(dict(states), {state: count for state, count in self.expected["etats"].items() if count})
        notifs = [d.incident_id for d in decisions if d.nouvelle_notification]
        self.assertEqual(len(set(notifs)), self.expected["incidents_operationnels"]["notifications"])
        self.assertEqual(len(notifs), len(self.session.engine.incidents()))
        self.assertEqual([d.rang_origine for d in decisions if d.rang_cible_planifie > self.session.last],
                         [1133, 1134, 1135, 1136, 1137])
        self.assertTrue(all(d.regression for d in decisions[-5:]))

    def test_seek_replays_origin_and_reset_isolates_sessions(self):
        second = ReplaySession(DecisionEngine.load(), 967, 1137)
        self.session.seek(self.data, 1083)
        self.assertEqual(self.session.engine.journal()[-1].etat, "VIGILANCE")
        self.assertFalse(self.session.running)
        self.assertEqual(second.count, 0)
        self.session.seek(self.data, 973)
        self.assertEqual(self.session.count, 7)
        self.assertEqual(self.session.engine.journal()[-1].etat, "FORTE UTILISATION OBSERVÉE")
        second.step(self.data)
        self.session.reset()
        self.assertEqual(self.session.engine.journal(), ())
        self.assertEqual(self.session.engine.incidents(), ())
        self.assertEqual(second.count, 1)
        self.assertEqual(len(second.engine.incidents()), 1)

    def test_no_future_model_inputs_or_outcomes(self):
        records = self.held.head(1).to_dict(orient="records")
        before = self.session.step(self.data)
        self.session.reset()
        changed = self.data.copy()
        changed.loc[968:, "prb_ul"] *= 50
        self.assertEqual(self.session.step(changed), before)
        self.assertEqual(self.session.engine.revealed_outcomes(records), [])
        for _ in range(4):
            self.session.step(self.data)
        self.assertEqual(self.session.engine.revealed_outcomes(records), [])
        self.session.step(self.data)
        self.assertEqual(self.session.engine.revealed_outcomes(records)[0]["retro_type_resultat"], "FP")
        self.assertNotIn("retro_type_resultat", before.to_dict())
