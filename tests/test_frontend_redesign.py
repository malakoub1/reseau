"""Non-régression de la représentation causale du frontend 2.0."""

import json
import unittest

from app.redesign.live import frame_payload
from app.services.data_loader import measures
from app.services.replay_service import ReplaySession
from models.decision_engine import DecisionEngine


class RedesignSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = measures()

    def setUp(self):
        self.session = ReplaySession(DecisionEngine.load(), 967, 1137)

    def frame(self, **kwargs):
        return frame_payload(self.session.snapshot(self.data), self.session.speed, engine=self.session.engine, **kwargs)

    def test_observation_forecast_and_explanation_share_the_origin(self):
        self.session.seek(self.data, 972)
        previous = self.frame(panel="explain")
        self.session.step(self.data)
        current = self.frame(panel="explain")
        for rank, prb, payload in [(972, 7121, previous), (973, 10582, current)]:
            data = json.loads(payload["plot"])["data"]
            self.assertEqual((data[0]["x"][-1], data[0]["y"][-1]), (rank, prb))
            self.assertEqual((data[-1]["x"], data[-1]["mode"]), ([rank + 5], "markers"))
            self.assertIn(f'data-rank="{rank}" data-count="{rank - 966}"', payload["html"])
            self.assertIn(f"Rang {rank}", payload["dialog"])
            self.assertEqual(payload["dialog"].count('class="ai-shap-row"'), 5)
        self.assertIn("log-odds", previous["dialog"])
        self.assertIn("Non applicable", current["html"])
        self.assertIn("unité source", current["dialog"])

    def test_unavailable_frame_preserves_observation_and_no_forecast(self):
        altered = self.data.copy()
        altered.iloc[966, altered.columns.get_loc("prb_ul")] = float("nan")
        self.session.step(altered)
        snapshot = self.session.snapshot(altered)
        payload = frame_payload(snapshot, 1)
        self.assertIn('data-state="INDISPONIBLE"', payload["html"])
        self.assertIn('data-action="explain" class="" disabled', payload["html"])
        figure = json.loads(payload["plot"])["data"]
        self.assertEqual(figure[0]["y"][-1], 6064)
        self.assertEqual(len(figure), 2)

    def test_journal_reveals_results_only_at_observation_and_identifies_tail(self):
        self.session.seek(self.data, 971)
        waiting = self.frame(panel="journal", panel_rank=967)["dialog"]
        self.assertIn("En attente", waiting)
        self.assertNotIn("7\u202f121", waiting)
        self.session.step(self.data)
        ready = self.frame(panel="journal", panel_rank=967)["dialog"]
        self.assertIn("7\u202f121", ready)
        self.assertIn("Faux positif", ready)
        self.session.seek(self.data, 1137)
        for rank in range(1133, 1138):
            with self.subTest(rank=rank):
                tail = self.frame(panel="journal", panel_rank=rank)["dialog"]
                self.assertIn(f"Rang cible {rank + 5}", tail)
                self.assertIn("Hors de la trace", tail)
