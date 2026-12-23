"""Captures du serveur local et export PDF des figures vectorielles du rapport."""

import base64
import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import sleep
from xml.etree import ElementTree


V4 = Path(__file__).resolve().parents[1]
ROOT = V4.parents[1]
OUT = V4 / "figures/application"
SCRIPT = ROOT / "results/frontend_redesign/check_browser.py"
spec = importlib.util.spec_from_file_location("browser_checks", SCRIPT)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
checks.BASE = "http://127.0.0.1:8524"
checks.CDP = "http://127.0.0.1:9248"
FRAME = checks.FRAME


def save(browser, label):
    assert not browser.js("!!document.querySelector('[data-testid=stException], [data-testid=stAlertContainer]')")
    browser.send("Input.dispatchMouseEvent", type="mouseMoved", x=1, y=1)
    sleep(.16)
    png = browser.send("Page.captureScreenshot", format="png", fromSurface=True)["data"]
    (OUT / f"{label}.png").write_bytes(base64.b64decode(png))


def capture_running(browser, label):
    expression = f"Number(document.querySelector({json.dumps(FRAME)})?.dataset.rank)"
    for _ in range(5):
        rank = browser.js(expression)
        if not rank or "En lecture" not in browser.text(FRAME):
            continue
        save(browser, label)
        if browser.js(expression) == rank and "En lecture" in browser.text(FRAME):
            return rank
    raise AssertionError("L’image du replay en lecture doit afficher un rang stable.")


def replay_evidence(browser, expected, rank):
    browser.frame(rank)
    frame = browser.js(f"""(() => {{
        const frame = document.querySelector({json.dumps(FRAME)});
        const plot = frame.querySelector('[data-ai-plot]');
        return {{rank: Number(frame.dataset.rank), count: Number(frame.dataset.count), state: frame.dataset.state,
                 lastHistory: plot.data[0].x.at(-1), observed: plot.data[0].y.at(-1),
                 target: plot.data.at(-1).x[0], forecast: plot.data.at(-1).y[0],
                 mode: plot.data.at(-1).mode, score: frame.querySelectorAll('.ai-number')[2].innerText,
                 advice: frame.querySelector('.ai-advice-primary').innerText}};
    }})()""")
    row = expected[rank]
    assert (frame["rank"], frame["lastHistory"], frame["count"], frame["target"]) == (rank, rank, rank - 966, rank + 5)
    assert frame["mode"] == "markers" and frame["state"] == row["etat"]
    assert frame["observed"] == float(row["prb_ul_actuels"])
    assert abs(frame["forecast"] - float(row["prevision_prb_ul_t_plus_5"])) < .001
    assert frame["advice"] == json.loads(row["recommandations_json"])[0]
    score = float(row["score_classifieur"]) if row["score_classifieur"] else None
    display = "Non applicable" if score is None else f"{score:.3f}".replace(".", ",")
    assert frame["score"] == display
    return frame


def capture(browser):
    with (ROOT / "results/phase06/decision_log.csv").open(encoding="utf-8", newline="") as file:
        expected = {int(row["rang_origine"]): row for row in csv.DictReader(file)}
    evidence = {}
    for w, h in checks.RESOLUTIONS:
        suffix = f"{w}x{h}"
        browser.resize(w, h)
        browser.navigate("", "AI-WiNet")
        browser.wait_text("85,7 %")
        browser.plots()
        evidence[suffix] = {"identity": checks.check_identity(browser), "replay": {}}
        save(browser, f"overview-{suffix}")
        browser.click('[data-testid="stSidebar"] a[href$="analytics"]')
        browser.wait_text("Network Analytics", "h1")
        browser.plots()
        save(browser, f"analytics-{suffix}")
        browser.click("button", "Relation PRB–débit")
        browser.wait_text("0,976")
        browser.plots()
        save(browser, f"relation-{suffix}")
        browser.click('[data-testid="stSidebar"] a[href$="live"]')
        browser.wait_text("Prêt · 0/171", FRAME)
        browser.act("toggle")
        browser.wait_text("En lecture", FRAME)
        evidence[suffix]["rang_capture_en_lecture"] = capture_running(browser, f"replay-lecture-{suffix}")
        browser.act("toggle")
        browser.wait_text("En pause", FRAME)
        browser.choose("seek", 967)
        browser.frame(967)
        for rank in range(968, 1007):
            browser.act("step")
            browser.frame(rank)
            if rank in (969, 972, 973, 974, 1006):
                evidence[suffix]["replay"][rank] = replay_evidence(browser, expected, rank)
                save(browser, f"replay-{rank}-{suffix}")
            if rank == 969:
                browser.act("explain")
                browser.wait_text("Rang 969", "dialog[open]")
                browser.wait_text("0,943", "dialog[open]")
                save(browser, f"treeshap-969-{suffix}")
                browser.act("close")
                checks.until(lambda: browser.js("!document.querySelector('dialog[open]')"))
        browser.choose("seek", 1083)
        evidence[suffix]["replay"][1083] = replay_evidence(browser, expected, 1083)
        evidence[suffix]["replay_viewport"] = checks.visible_live(browser)
        save(browser, f"replay-1083-{suffix}")
        browser.click('[data-testid="stSidebar"] a[href$="results"]')
        browser.wait_text("Results", "h1")
        browser.wait_text("Tendance récente")
        browser.plots()
        save(browser, f"results-classification-{suffix}")
        browser.click('[role="tab"]', "Régression")
        browser.wait_text("55,9 %")
        browser.plots()
        save(browser, f"results-regression-{suffix}")
        browser.click('[role="tab"]', "TreeSHAP global")
        browser.wait_text("Les cinq variables les plus influentes")
        browser.plots()
        save(browser, f"results-treeshap-{suffix}")
        print(suffix, "captures et instantanés vérifiés", flush=True)
    assert not browser.errors and not browser.external
    evidence["requêtes_distantes"] = sorted(browser.external)
    (V4 / "controle/captures.json").write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def export_vectors(browser):
    sources = [(path, V4 / "figures/scientifiques" / path.relative_to(ROOT / "figures").with_suffix(".pdf"))
               for path in sorted((ROOT / "figures").rglob("*.svg"))]
    sources.append((ROOT / "app/redesign/assets/logo.svg", V4 / "logos/ai-winet.pdf"))
    browser.send("Page.enable")
    for source, target in sources:
        svg = source.read_text(encoding="utf-8")
        x, y, width, height = ElementTree.fromstring(svg).attrib["viewBox"].split()
        markup = svg[svg.index("<svg"):]
        html = (f'<meta charset="utf-8"><style>@page {{size:{width}px {height}px;margin:0}}'
                f'html,body{{margin:0}} svg{{width:{width}px;height:{height}px;display:block}}</style>{markup}')
        data = base64.b64encode(html.encode()).decode()
        browser.send("Page.navigate", url=f"data:text/html;base64,{data}")
        checks.until(lambda: browser.js("document.readyState === 'complete' && !!document.querySelector('svg')"))
        pdf = browser.send("Page.printToPDF", preferCSSPageSize=True, printBackground=True)["data"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(base64.b64decode(pdf))
    print(len(sources), "figures vectorielles exportées", flush=True)


def main():
    with (V4 / "controle/streamlit.log").open("w", encoding="utf-8") as log:
        server = subprocess.Popen([sys.executable, "-B", "-m", "streamlit", "run", "app/ai_winet.py", "--server.port", "8524"],
                                  cwd=ROOT, stdout=log, stderr=log, creationflags=checks.FLAGS)
        try:
            checks.until(lambda: checks.fetch(checks.BASE + "/_stcore/health") == b"ok", 40)
            with TemporaryDirectory(prefix="aiwinet-v4-", ignore_cleanup_errors=True) as profile:
                chrome = subprocess.Popen([str(checks.CHROME), "--headless=new", "--disable-background-networking", "--no-first-run",
                    "--remote-debugging-port=9248", f"--user-data-dir={profile}",
                    "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost", "about:blank"],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=checks.FLAGS)
                try:
                    entries = checks.until(lambda: json.loads(checks.fetch(checks.CDP + "/json/list")))
                    browser = checks.Browser(next(p["webSocketDebuggerUrl"] for p in entries if p["type"] == "page"))
                    capture(browser)
                    export_vectors(browser)
                    browser.socket.close()
                finally:
                    chrome.terminate()
                    chrome.wait(timeout=10)
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__ == "__main__":
    main()
