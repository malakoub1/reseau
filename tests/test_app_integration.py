"""Tests de navigation et d’interactions avec le runner natif Streamlit."""

from hashlib import sha256
import unittest

from streamlit.testing.v1 import AppTest

from app.components.layout import PAGES
from app.services.data_loader import ROOT, read_json


APP = ROOT / "app/streamlit_app.py"


class AppIntegrationTests(unittest.TestCase):
    def app(self, page):
        ui = AppTest.from_file(str(APP), default_timeout=30)
        ui.query_params["page"] = page
        return ui.run()

    def check_ui(self, ui):
        self.assertFalse(ui.exception, [error.message for error in ui.exception])
        self.assertFalse(ui.error, [error.value for error in ui.error])

    def test_all_six_pages_and_charts(self):
        ui = self.app("command")
        for page in PAGES:
            with self.subTest(page=page):
                ui.radio(key="page").set_value(page).run()
                self.check_ui(ui)
                self.assertEqual(ui.session_state.page, page)
                if page != "replay":
                    self.assertGreater(len(ui.get("plotly_chart")), 0)

    def test_analytics_filters_and_download(self):
        ui = self.app("analytics")
        ui.slider(key="analytics_range").set_value((100, 180)).run()
        ui.selectbox(key="analytics_direction").set_value("DL").run()
        self.check_ui(ui)
        selector = ui.multiselect(key="analytics_metrics_DL")
        self.assertEqual(selector.options, ["PRB DL", "Débit DL", "Volume DL", "Délai RLC DL"])
        selector.set_value(["prb_dl"]).run()
        self.check_ui(ui)
        self.assertEqual(len(ui.get("download_button")), 1)

    def test_prediction_high_and_retro_mode(self):
        ui = self.app("predictive")
        ui.number_input(key="predict_rank").set_value(973).run()
        self.check_ui(ui)
        self.assertTrue(any("Non applicable" in item.value for item in ui.get("html")))
        ui.radio(key="predict_mode").set_value("Analyse rétrospective").run()
        self.check_ui(ui)
        self.assertTrue(any("Résultats observés" in item.value for item in ui.get("html")))

    def test_xai_case_navigation(self):
        ui = self.app("xai")
        ui.selectbox(key="xai_case").set_value("1117 · Pic fortement sous-estimé").run()
        self.check_ui(ui)
        self.assertEqual(ui.number_input(key="xai_rank").value, 1117)
        self.assertEqual(ui.selectbox(key="xai_local_task").value, "regression")

    def test_replay_step_refresh_and_reset(self):
        ui = self.app("replay")
        ui.button(key="replay_step").click().run()
        self.check_ui(ui)
        self.assertEqual(ui.session_state.replay_session.count, 1)
        ui.run()
        self.check_ui(ui)
        self.assertEqual(ui.session_state.replay_session.count, 1)
        self.assertEqual(len(ui.session_state.replay_session.engine.incidents()), 1)
        ui.selectbox(key="replay_speed").set_value(10).run()
        self.assertEqual(ui.session_state.replay_session.speed, 10)
        ui.button(key="replay_reset").click().run()
        self.check_ui(ui)
        self.assertEqual(ui.session_state.replay_session.count, 0)

    def test_replay_play_pause_resume_buttons(self):
        ui = self.app("replay")
        ui.button(key="replay_play").click().run()
        self.check_ui(ui)
        self.assertTrue(ui.session_state.replay_session.running)
        ui.button(key="replay_pause").click().run()
        self.check_ui(ui)
        self.assertFalse(ui.session_state.replay_session.running)
        count = ui.session_state.replay_session.count
        ui.run()
        self.assertEqual(ui.session_state.replay_session.count, count)
        ui.button(key="replay_play").click().run()
        self.check_ui(ui)
        self.assertTrue(ui.session_state.replay_session.running)

    def test_locked_model_hashes(self):
        manifest = read_json("results/phase04/final_model_manifest.json")
        before = {path: sha256((ROOT / path).read_bytes()).hexdigest()
                  for path in (item["chemin"] for item in manifest["modeles"].values())}
        self.check_ui(self.app("predictive"))
        after = {path: sha256((ROOT / path).read_bytes()).hexdigest() for path in before}
        self.assertEqual(before, after)
        self.assertTrue(all(after[item["chemin"]] == item["sha256_apres"] for item in manifest["modeles"].values()))
