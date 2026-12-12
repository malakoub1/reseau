"""Tests de politique et de replay avec les modèles verrouillés."""

from hashlib import sha256
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from models.decision_engine import (
    ALERT, HIGH, NORMAL, UNAVAILABLE, WATCH, DecisionEngine, Policy, operational_state,
)


ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"


class RuleTests(unittest.TestCase):
    def setUp(self):
        self.policy = Policy(**json.loads((MODEL_DIR / "decision_policy.json").read_text(encoding="utf-8")))

    def test_four_states_and_exact_thresholds(self):
        cases = [
            (8004, .399, 8004, NORMAL), (8004, .399, 8005, WATCH),
            (8004, .4, 8004, ALERT), (8004, .4, 8005, ALERT), (8005, None, 8004, HIGH),
            (9000, .95, 7500, HIGH), (8004, None, 9000, UNAVAILABLE),
            (8004, np.inf, 7400, UNAVAILABLE), (8005, None, np.inf, UNAVAILABLE),
        ]
        for current, score, forecast, expected in cases:
            with self.subTest(current=current, score=score, forecast=forecast):
                self.assertEqual(operational_state(current, score, forecast, self.policy), expected)


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = pd.read_csv(ROOT / "data/OAI_KPM_clean.csv")
        cls.cls = pd.read_csv(ROOT / "results/phase04/classification_test_predictions.csv")
        cls.reg = pd.read_csv(ROOT / "results/phase04/regression_test_predictions.csv")
        cls.manifest = json.loads((ROOT / "results/phase04/final_model_manifest.json").read_text(encoding="utf-8"))
        cls.engine = DecisionEngine.load()

    def setUp(self):
        self.engine.reset()

    def history(self, rank):
        return self.raw.iloc[rank - 20:rank + 1].copy()

    def test_incomplete_missing_and_nonfinite(self):
        bad = self.history(967)
        variants = [bad.iloc[1:], bad.drop(columns="prb_ul"), bad.assign(delay_dl=np.inf),
                    bad.assign(volume_dl=np.nan), bad.assign(retro_target=1)]
        for i, sample in enumerate(variants):
            with self.subTest(variant=i):
                self.assertEqual(self.engine.decide(sample, origin_rank=967 + i).etat, UNAVAILABLE)

    def test_incoherent_time(self):
        bad = self.history(967)
        bad.loc[967, "timestamp"] = bad.loc[966, "timestamp"]
        self.assertEqual(self.engine.decide(bad, origin_rank=967).etat, UNAVAILABLE)
        self.assertNotEqual(self.engine.decide(self.history(968), origin_rank=968).etat, UNAVAILABLE)
        self.assertEqual(self.engine.decide(self.history(967), origin_rank=969).etat, UNAVAILABLE)

    def test_forecast_failure_is_unavailable(self):
        with patch("models.decision_engine._running_forecast", side_effect=RuntimeError("Test d’inférence")):
            item = self.engine.decide(self.history(967), origin_rank=967)
        self.assertEqual(item.etat, UNAVAILABLE)
        self.assertIsNone(item.regression)

    def test_missing_model(self):
        with patch("models.decision_engine.LockedExplainer", side_effect=FileNotFoundError("Modèle absent")):
            engine = DecisionEngine.load()
        self.assertEqual(engine.decide(self.history(967), origin_rank=967).etat, UNAVAILABLE)

    def test_high_skips_classification(self):
        rank = int(self.raw.index[(self.raw.index >= 967) & self.raw.prb_ul.ge(8005)][0])
        with patch.dict(self.engine._model_errors, {"classification": "Modèle absent"}):
            item = self.engine.decide(self.history(rank), origin_rank=rank)
        self.assertEqual(item.etat, HIGH)
        self.assertEqual(item.statut_classifieur, "non_applicable")
        self.assertIsNone(item.classification)
        self.assertIsNotNone(item.regression)

    def test_causality_and_json_serialization(self):
        history = self.history(967)
        first = self.engine.decide(history, origin_rank=967)
        mutated = self.raw.copy()
        mutated.loc[968:, ["prb_ul", "throughput_dl"]] *= 50
        self.engine.reset()
        second = self.engine.decide(mutated.iloc[947:968], origin_rank=967)
        self.assertEqual(first, second)
        self.assertEqual(len(first.classification.contributions), 5)
        json.dumps(first.to_dict(), allow_nan=False)

    def test_journal_and_incident_grouping(self):
        decisions = [self.engine.decide(self.history(rank), origin_rank=rank) for rank in (967, 968, 970)]
        self.assertEqual([item.etat for item in decisions], [ALERT, ALERT, ALERT])
        self.assertEqual([item.nouvelle_notification for item in decisions], [True, False, True])
        self.assertEqual(decisions[0].incident_id, decisions[1].incident_id)
        self.assertNotEqual(decisions[0].incident_id, decisions[2].incident_id)
        self.assertEqual(self.engine.incidents()[0].motif_cloture, "saut_de_rang")
        self.assertIsNone(self.engine.incidents()[1].cloture_rang)
        self.assertEqual(len(self.engine.journal()), 3)
        self.engine.reset()
        self.assertEqual(self.engine.journal(), ())
        self.assertEqual(self.engine.incidents(), ())

    def test_incident_closes_on_state_change(self):
        for rank in range(967, 975):
            self.engine.decide(self.history(rank), origin_rank=rank)
        self.assertTrue(any(item.motif_cloture == "changement_etat" for item in self.engine.incidents()))

    def test_revelation_waits_for_full_horizon(self):
        records = self.cls.head(2).to_dict(orient="records")
        for rank in range(967, 972):
            self.engine.decide(self.history(rank), origin_rank=rank)
        self.assertEqual(self.engine.revealed_outcomes(records), [])
        self.engine.decide(self.history(972), origin_rank=972)
        outcomes = self.engine.revealed_outcomes(records)
        self.assertEqual([item["rang_origine"] for item in outcomes], [967])
        self.assertEqual(outcomes[0]["retro_type_resultat"], "FP")
        json.dumps(outcomes, allow_nan=False)
        self.assertNotIn("retro_type_resultat", self.engine.journal()[0].to_dict())
        self.assertNotIn("retro_type_resultat", self.engine.incidents()[0].to_dict())

    def test_all_phase04_predictions_and_model_hashes(self):
        previous = {}
        for spec in self.manifest["modeles"].values():
            path = ROOT / spec["chemin"]
            previous[path] = sha256(path.read_bytes()).hexdigest()
            self.assertEqual(previous[path], spec["sha256_apres"])
        actual = {rank: self.engine.decide(self.history(rank), origin_rank=rank)
                  for rank in range(967, 1138)}
        self.assertTrue(all(item.etat != UNAVAILABLE for item in actual.values()))
        scores = np.array([actual[rank].classification.prediction for rank in self.cls.rang_origine], dtype="float32")
        forecasts = np.array([actual[rank].regression.prediction for rank in self.reg.rang_origine], dtype="float32")
        np.testing.assert_array_equal(scores, self.cls.score_xgboost.to_numpy(dtype="float32"))
        np.testing.assert_array_equal(scores >= .4, self.cls.alerte_predite)
        np.testing.assert_array_equal(forecasts, self.reg.prevision_xgboost.to_numpy(dtype="float32"))
        self.assertEqual({path: sha256(path.read_bytes()).hexdigest() for path in previous}, previous)


if __name__ == "__main__":
    unittest.main()
