"""Non-régression des instantanés de supervision et de leur navigation."""

import json
import unittest

import pandas as pd
from streamlit.testing.v1 import AppTest

from app.components.replay_frame import frame_payload
from app.services.data_loader import ROOT
from app.services.replay_service import SPEEDS, ReplaySession
from models.decision_engine import ALERT, HIGH, DecisionEngine


class ReplayFrameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pd.read_csv(ROOT / "data/OAI_KPM_clean.csv")

    def setUp(self):
        self.session = ReplaySession(DecisionEngine.load(), 967, 1137)

    def assert_frame(self, snapshot, rank, state, prb, score, forecast, recommendation):
        item = snapshot.current
        self.assertEqual((item.rang_origine, item.etat, item.prb_ul_actuels), (rank, state, prb))
        self.assertEqual(snapshot.count, rank - 966)
        self.assertEqual(dict(snapshot.measurements)["prb_ul"], prb)
        self.assertEqual(snapshot.history[-1], (rank, prb))
        self.assertEqual(item.timestamp_origine, pd.Timestamp(self.data.iloc[rank]["timestamp"]).isoformat())
        self.assertAlmostEqual(item.regression.prediction, forecast, places=3)
        self.assertEqual(item.recommandations[0], recommendation)
        if score is None:
            self.assertIsNone(item.classification)
            self.assertEqual(item.statut_classifieur, "non_applicable")
        else:
            self.assertAlmostEqual(item.classification.prediction, score, places=6)
        payload = frame_payload(snapshot)
        self.assertEqual(payload["html"].count('class="replay-frame"'), 1)
        self.assertIn(f'data-rank="{rank}" data-count="{rank - 966}"', payload["html"])
        self.assertIn(f'data-state="{state}"', payload["html"])
        self.assertIn(recommendation, payload["html"])
        figure = json.loads(payload["plot"])
        self.assertEqual(figure["data"][0]["x"][-1], rank)
        self.assertEqual(figure["data"][1]["x"], [rank + 5])
        self.assertEqual(figure["data"][1]["mode"], "markers")

    def test_snapshot_is_stable_across_the_transition_and_publication(self):
        self.session.seek(self.data, 972)
        previous = self.session.snapshot(self.data)
        self.session.step(self.data)
        current = self.session.snapshot(self.data)
        self.assert_frame(previous, 972, ALERT, 7121, .926063, 8217.39355, "Inspecter les ressources radio UL.")
        self.assert_frame(current, 973, HIGH, 10582, None, 3748.45459,
                          "Examiner les ressources radio effectivement disponibles.")
        self.assertEqual(len(previous.incidents), 1)
        self.assertIsNone(previous.incidents[0].cloture_rang)
        self.assertEqual(current.incidents[0].cloture_rang, 973)

    def test_transition_pause_and_resume_at_each_speed(self):
        for speed in SPEEDS:
            with self.subTest(speed=speed):
                self.session.seek(self.data, 971)
                self.session.set_speed(speed, now=0)
                self.session.resume(now=10)
                # Un rerun retardé vaut une seule image au premier tick.
                self.assertEqual([d.rang_origine for d in self.session.tick(self.data, now=20)], [972])
                self.session.pause()
                self.assertEqual(self.session.tick(self.data, now=100), ())
                self.assertEqual(self.session.snapshot(self.data).current.etat, ALERT)
                self.session.resume(now=101)
                self.assertEqual([d.rang_origine for d in self.session.tick(self.data, now=101)], [973])
                self.assertEqual(self.session.snapshot(self.data).current.etat, HIGH)
                self.assertEqual(sum(d.nouvelle_notification for d in self.session.engine.journal()), 1)

    def test_snapshot_retains_no_future_observation(self):
        self.session.seek(self.data, 972)
        original = self.session.snapshot(self.data)
        modified = self.data.copy()
        modified.loc[973:, "prb_ul"] = -1
        self.assertEqual(original, self.session.snapshot(modified))
        self.assertEqual(original.history[-1][0], 972)

    def test_navigation_pauses_and_keeps_the_same_journal(self):
        ui = AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=35)
        ui.query_params["page"] = "replay"
        ui.run()
        ui.selectbox(key="replay_speed").set_value(10).run()
        ui.button(key="replay_play").click().run()
        self.assertTrue(ui.session_state.replay_session.running)
        count = ui.session_state.replay_session.count
        ui.radio(key="page").set_value("command").run()
        self.assertFalse(ui.session_state.replay_session.running)
        ui.radio(key="page").set_value("replay").run()
        self.assertEqual(ui.session_state.replay_session.count, count)
        self.assertEqual(ui.selectbox(key="replay_speed").value, 10)
        self.assertEqual(ui.session_state.replay_session.speed, 10)
        self.assertFalse(ui.exception)
