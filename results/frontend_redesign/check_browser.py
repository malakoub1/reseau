"""Captures et contrôles de la démonstration locale dans Chrome, via CDP."""

import base64
import csv
import json
import os
from pathlib import Path
from statistics import correlation
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from urllib.request import urlopen

import websocket


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
REHEARSAL = "--rehearsal" in sys.argv
PORT, DEBUG_PORT = (8521, 9245) if REHEARSAL else (8520, 9244)
BASE = f"http://127.0.0.1:{PORT}"
CDP = f"http://127.0.0.1:{DEBUG_PORT}"
CHROME = Path(os.environ.get("AIWINET_CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe"))
FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)
RESOLUTIONS = [(1920, 1080), (1366, 768)]
CASES = {967: "Alerte préventive", 974: "Surveillance normale", 1083: "Vigilance", 973: "Forte utilisation observée"}
FRAME = "[data-ai-live-root] > div:first-child > .ai-live"


def until(call, timeout=30):
    end = monotonic() + timeout
    while monotonic() < end:
        try:
            result = call()
            if result:
                return result
        except OSError:
            pass
        sleep(.08)
    raise AssertionError(f"Délai de {timeout} secondes dépassé")


def fetch(url):
    with urlopen(url, timeout=1) as response:
        return response.read()


class Browser:
    def __init__(self, address):
        self.socket = websocket.create_connection(address, suppress_origin=True, timeout=15)
        self.sequence = 0
        self.external = set()
        self.errors = []
        self.send("Network.enable")
        self.send("Runtime.enable")
        self.send("Network.setBlockedURLs", urls=["https://*"])

    def send(self, method, **params):
        self.sequence += 1
        self.socket.send(json.dumps({"id": self.sequence, "method": method, "params": params}))
        while True:
            message = json.loads(self.socket.recv())
            if message.get("method") == "Network.requestWillBeSent":
                url = message["params"]["request"]["url"]
                if url.startswith(("http://", "https://")) and not url.startswith(BASE + "/"):
                    self.external.add(url)
            if message.get("method") == "Runtime.exceptionThrown":
                self.errors.append(message["params"]["exceptionDetails"].get("exception", {}))
            if message.get("id") == self.sequence:
                if "error" in message:
                    raise RuntimeError(message["error"])
                return message.get("result", {})

    def js(self, expression):
        result = self.send("Runtime.evaluate", expression=expression, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in result:
            raise AssertionError(result["exceptionDetails"])
        return result["result"].get("value")

    def text(self, selector):
        return self.js(f"document.querySelector({json.dumps(selector)})?.innerText || ''")

    def wait_text(self, phrase, selector="body", timeout=30):
        return until(lambda: phrase in self.text(selector), timeout)

    def resize(self, w, h):
        self.send("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
        assert self.js("window.devicePixelRatio === 1")

    def navigate(self, route, title):
        self.send("Page.navigate", url=f"{BASE}/{route}")
        self.wait_text(title, "h1")

    def click(self, selector, label=None):
        def click_element():
            return self.js(f"""(() => {{
                const item = [...document.querySelectorAll({json.dumps(selector)})].find(el =>
                    !el.disabled && el.getBoundingClientRect().width &&
                    ({json.dumps(label)} === null || el.textContent.trim() === {json.dumps(label)}));
                if (!item) return false;
                item.click(); return true;
            }})()""")
        try:
            until(click_element, 12)
        except AssertionError as error:
            context = self.js("[...document.querySelectorAll('a,button')].filter(e=>e.getBoundingClientRect().width)"
                              ".map(e=>[e.getAttribute('href'),e.getAttribute('data-testid'),e.innerText]).slice(0,45)")
            raise AssertionError((selector, label, context)) from error

    def act(self, command):
        self.click(f'button[data-action="{command}"]')

    def choose(self, command, value):
        until(lambda: self.js(f"""(() => {{
            const el = document.querySelector('select[data-action="{command}"]');
            if (!el) return false;
            el.value = '{value}'; el.dispatchEvent(new Event('change', {{ bubbles: true }})); return true;
        }})()"""))

    def frame(self, rank):
        expression = f'document.querySelector({json.dumps(FRAME)})'
        until(lambda: self.js(f'{expression}?.dataset.rank === "{rank}" && '
                              f'!!{expression}?.querySelector("[data-ai-plot] .main-svg")'))
        return self.text(FRAME)

    def plots(self, count=1):
        until(lambda: self.js("[...document.querySelectorAll('.main-svg')].filter(e => "
                              "e.getBoundingClientRect().width>20 && e.querySelector('.trace')).length") >= count)

    def shot(self, folder, name):
        assert not self.js("!!document.querySelector('[data-testid=stException], [data-testid=stAlertContainer]')")
        assert self.js("document.documentElement.scrollWidth<=innerWidth+2")
        directory = OUT / "screenshots" / folder
        directory.mkdir(parents=True, exist_ok=True)
        png = self.send("Page.captureScreenshot", format="png", fromSurface=True)["data"]
        (directory / (name + ".png")).write_bytes(base64.b64decode(png))


def verify_frame(browser, rank):
    text = browser.frame(rank)
    plot = browser.js(f"""(() => {{
        const frame = document.querySelector({json.dumps(FRAME)});
        const plot = frame.querySelector('[data-ai-plot]');
        return {{ history: plot.data[0].x.at(-1), observed: plot.data[0].y.at(-1),
                 forecast: plot.data.at(-1).x, predicted: plot.data.at(-1).y,
                 mode: plot.data.at(-1).mode, count: Number(frame.dataset.count), state: frame.dataset.state }};
    }})()""")
    assert plot["history"] == rank and plot["forecast"] == [rank + 5], plot
    assert plot["mode"] == "markers" and plot["count"] == rank - 966, plot
    if rank == 972:
        assert plot["observed"] == 7121 and abs(plot["predicted"][0] - 8217.39355) < .01
        assert all(marker in text for marker in ("0,926", "Alerte préventive", "Inspecter les ressources radio UL.")), text
    if rank == 973:
        assert plot["observed"] == 10582 and abs(plot["predicted"][0] - 3748.45459) < .01
        assert all(marker in text for marker in ("Non applicable", "Forte utilisation observée",
                                                "Examiner les ressources radio effectivement disponibles.")), text
    return plot


def visible_live(browser):
    result = browser.js(f"""(() => {{
        const frame = document.querySelector({json.dumps(FRAME)});
        const parts = ['.ai-live-controls', '.ai-progress', '.ai-metrics', '[data-ai-plot]', '.ai-advice-primary'];
        return Object.fromEntries(parts.map(key => [key, Math.round(frame.querySelector(key).getBoundingClientRect().bottom)]));
    }})()""")
    assert all(position <= browser.js("innerHeight") for position in result.values()), result
    return result


def check_identity(browser):
    identity = until(lambda: browser.js("""(async () => {
        const logo = document.querySelector('.ai-brand img');
        const mark = document.querySelector('.ai-heading-mark');
        const link = document.querySelector('link[rel="shortcut icon"]');
        const active = document.querySelector('.st-key-ai_nav_current a');
        const action = document.querySelector('.st-key-ai_overview_action a');
        if (!logo?.naturalWidth || !mark?.naturalWidth || !link || !active || !action) return null;
        const favicon = new Image();
        favicon.src = link.href;
        try { await favicon.decode(); } catch { return null; }
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = 32;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(favicon, 0, 0, 32, 32);
        const pixel = [...ctx.getImageData(3, 16, 1, 1).data];
        return {logo_alt: logo.alt, logo_source: [logo.naturalWidth, logo.naturalHeight],
                overview_mark: [mark.naturalWidth, mark.naturalHeight], favicon: pixel,
                active_background: getComputedStyle(active).backgroundColor,
                action_background: getComputedStyle(action).backgroundColor};
    })()"""))
    assert identity["logo_alt"] == "AI-WiNet" and identity["logo_source"] == [151, 36], identity
    assert identity["overview_mark"] == [36, 36], identity
    assert identity["favicon"] == [91, 91, 214, 255], identity
    assert identity["active_background"] == "rgb(237, 238, 255)", identity
    assert identity["action_background"] == "rgb(91, 91, 214)", identity
    return identity


def capture_pages(browser, evidence):
    for w, h in RESOLUTIONS:
        size = f"{w}x{h}"
        browser.resize(w, h)
        start = monotonic()
        browser.navigate("", "AI-WiNet")
        browser.wait_text("2/2 modèles disponibles")
        browser.wait_text("85,7 %")
        browser.plots()
        browser.shot("overview", size)
        evidence.setdefault("identity", {})[size] = check_identity(browser)
        evidence["first_view_seconds"][size] = round(monotonic() - start, 2)
        browser.click('[data-testid="stSidebar"] a[href$="analytics"]')
        browser.wait_text("Network Analytics", "h1")
        browser.plots()
        browser.shot("analytics", size)
        browser.click("button", "Relation PRB–débit")
        browser.wait_text("0,976")
        browser.plots()
        browser.shot("analytics", size + "-relation")
        browser.click('[data-testid="stSidebar"] a[href$="live"]')
        browser.wait_text("Prêt · 0/171", FRAME)
        browser.act("step")
        browser.frame(967)
        evidence["live_viewport"][size] = visible_live(browser)
        browser.shot("live_intelligence", size)
        for rank, state in CASES.items():
            if rank != 967:
                browser.choose("seek", rank)
            assert state in browser.frame(rank)
            browser.shot("live_intelligence", f"{size}-rang-{rank}")
        browser.choose("seek", 967)
        browser.frame(967)
        browser.act("explain")
        browser.wait_text("log-odds", "dialog[open]")
        assert browser.js("document.querySelectorAll('dialog[open] .ai-shap-row').length") == 5
        browser.shot("live_intelligence", size + "-treeshap")
        browser.send("Input.dispatchKeyEvent", type="keyDown", key="Escape", windowsVirtualKeyCode=27)
        browser.send("Input.dispatchKeyEvent", type="keyUp", key="Escape", windowsVirtualKeyCode=27)
        until(lambda: browser.js("!document.querySelector('dialog[open]')"))
        browser.click('[data-testid="stSidebar"] a[href$="results"]')
        browser.wait_text("Results", "h1")
        browser.wait_text("Tendance récente")
        browser.plots()
        browser.shot("results", size)
        browser.click('[role="tab"]', "Régression")
        browser.wait_text("55,9 %")
        browser.plots()
        browser.shot("results", size + "-regression")
        browser.click('[role="tab"]', "TreeSHAP global")
        browser.wait_text("Les cinq variables les plus influentes")
        browser.plots()
        browser.shot("results", size + "-treeshap")
        print(f"Captures vérifiées à {size}", flush=True)


def check_session(browser, evidence):
    browser.resize(1600, 900)
    browser.click('[data-testid="stSidebar"] a[href$="live"]')
    browser.frame(967)
    browser.act("journal")
    browser.wait_text("En attente", "dialog[open]")
    browser.act("close")
    until(lambda: browser.js("!document.querySelector('dialog[open]')"))
    for rank in range(968, 973):
        browser.act("step")
        browser.frame(rank)
    evidence["rank_972"] = verify_frame(browser, 972)
    browser.act("journal")
    browser.wait_text("Rang cible 977", "dialog[open]")
    browser.choose("journal-rank", 967)
    browser.wait_text("Rang cible 972", "dialog[open]")
    browser.wait_text("7\u202f121", "dialog[open]")
    browser.act("close")
    until(lambda: browser.js("!document.querySelector('dialog[open]')"))
    browser.js(f"Plotly.relayout(document.querySelector('{FRAME} [data-ai-plot]'), "
               "{'xaxis.range': [949, 983]}).then(() => true)")
    browser.act("step")
    evidence["rank_973"] = verify_frame(browser, 973)
    assert browser.js(f"document.querySelector('{FRAME} [data-ai-plot]').layout.xaxis.range") == [949, 983]
    evidence["zoom_retained_at_973"] = [949, 983]
    browser.choose("speed", 5)
    until(lambda: browser.js("document.querySelector('[data-action=speed]')?.value === '5'"))
    browser.act("toggle")
    browser.wait_text("En lecture", FRAME)
    browser.act("toggle")
    browser.wait_text("En pause", FRAME)
    rank_at_pause = browser.js(f"document.querySelector('{FRAME}').dataset.rank")
    sleep(.5)
    assert browser.js(f"document.querySelector('{FRAME}').dataset.rank") == rank_at_pause
    browser.act("toggle")
    browser.wait_text("En lecture", FRAME)
    browser.click('[data-testid="stSidebar"] a[href$="analytics"]')
    browser.wait_text("Network Analytics", "h1")
    for handle in ("[data-testid=stSidebarCollapseButton] button", '[data-testid="stExpandSidebarButton"]'):
        browser.click(handle)
    check_filtered_correlation(browser, evidence)
    browser.click('[data-testid="stSidebar"] a[href$="live"]')
    browser.wait_text("En pause", FRAME)
    assert browser.js("document.querySelector('[data-action=speed]').value === '5'")
    browser.act("reset")
    browser.wait_text("Prêt · 0/171", FRAME)
    browser.choose("speed", 10)
    start = monotonic()
    browser.act("toggle")
    browser.wait_text("Terminé · 171/171", FRAME, timeout=50)
    evidence["complete_10x_seconds"] = round(monotonic() - start, 2)
    browser.frame(1137)
    browser.wait_text("Incidents · 26", FRAME)
    browser.act("journal")
    browser.wait_text("Hors de la trace", "dialog[open]")
    final = browser.text("dialog[open]")
    totals = {"décisions": 171, "notifications": 26, "surveillance normale": 55, "vigilance": 1,
              "alerte préventive": 67, "forte utilisation observée": 48, "indisponible": 0}
    for label, count in totals.items():
        assert f"{count} {label}" in final, final
    for rank in range(1133, 1137):
        browser.choose("journal-rank", rank)
        browser.wait_text(f"Rang cible {rank + 5}", "dialog[open]")
        assert "Hors de la trace" in browser.text("dialog[open]")
    evidence["final_journal"] = {**totals, "origines_hors_trace": list(range(1133, 1138))}
    evidence["session_checks_resolution"] = [1600, 900]
    evidence["offline_requests"] = sorted(browser.external)
    assert not browser.external, browser.external
    assert not browser.errors, browser.errors

    tab = browser.send("Target.createTarget", url="about:blank")["targetId"]
    entry = until(lambda: next((page for page in json.loads(fetch(CDP + "/json/list")) if page["id"] == tab), None))
    other = Browser(entry["webSocketDebuggerUrl"])
    try:
        other.navigate("live", "Live Intelligence")
        other.wait_text("Prêt · 0/171", FRAME)
        other.act("step")
        other.frame(967)
        assert "171 décisions" in browser.text("dialog[open]")
        evidence["session_isolation"] = True
    finally:
        other.socket.close()


def check_filtered_correlation(browser, evidence):
    browser.click("button", "Relation PRB–débit")
    browser.wait_text("0,976")
    handles = until(lambda: browser.js("""[...document.querySelectorAll('[data-testid=stSlider] input[type=range]')].map(el => {
        const target = el.closest('.react-aria-SliderThumb') || el.parentElement.parentElement;
        const rect = target.getBoundingClientRect();
        return [rect.x + rect.width / 2, rect.y + rect.height / 2];
    })"""))
    (x0, y), (x1, _) = handles
    x = x0 + (x1 - x0) / 3
    browser.send("Input.dispatchMouseEvent", type="mousePressed", x=x0, y=y, button="left", buttons=1, clickCount=1)
    browser.send("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y, button="left", buttons=1)
    browser.send("Input.dispatchMouseEvent", type="mouseReleased", x=x, y=y, button="left", clickCount=1)
    left = int(until(lambda: browser.js("Number(document.querySelector('[data-testid=stSlider] input[type=range]').value)")))
    assert 0 < left < 1137
    with (ROOT / "data/OAI_KPM_clean.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))[left:]
    r = correlation([float(row["prb_ul"]) for row in rows], [float(row["throughput_ul"]) for row in rows])
    browser.wait_text(f"{r:.3f}".replace(".", ","))
    browser.wait_text(str(len(rows)), ".ai-metrics")
    evidence["correlation_selection"] = {"ranks": [left, 1137], "pearson": r}


def rehearse(browser):
    """Parcours complet à un rythme de présentation, avec temps de lecture."""
    browser.resize(1366, 768)
    browser.navigate("", "AI-WiNet")
    browser.wait_text("85,7 %")
    browser.plots()
    start = monotonic()
    marks = {"overview": 0}

    def at(seconds):
        sleep(max(0, seconds - (monotonic() - start)))

    def stamp(label):
        marks[label] = round(monotonic() - start, 1)

    at(28)
    browser.click('[data-testid="stSidebar"] a[href$="analytics"]')
    browser.wait_text("Network Analytics", "h1")
    browser.plots()
    stamp("serie")
    at(43)
    browser.click("button", "Relation PRB–débit")
    browser.wait_text("0,976")
    stamp("relation")
    at(59)
    browser.click('[data-testid="stSidebar"] a[href$="live"]')
    browser.wait_text("Prêt · 0/171", FRAME)
    browser.act("toggle")
    browser.frame(967)
    browser.act("toggle")
    browser.wait_text("En pause", FRAME)
    browser.choose("seek", 967)
    browser.frame(967)
    stamp("alerte")
    at(80)
    browser.act("explain")
    browser.wait_text("Cinq principales contributions TreeSHAP", "dialog[open]")
    stamp("treeshap_local")
    at(109)
    browser.act("close")
    until(lambda: browser.js("!document.querySelector('dialog[open]')"))
    browser.choose("seek", 973)
    verify_frame(browser, 973)
    stamp("forte_utilisation")
    at(126)
    browser.act("step")
    assert "Surveillance normale" in browser.frame(974)
    stamp("surveillance_normale")
    at(136)
    browser.choose("seek", 1083)
    assert "Vigilance" in browser.frame(1083)
    stamp("vigilance")
    at(152)
    browser.click('[data-testid="stSidebar"] a[href$="results"]')
    browser.wait_text("Tendance récente")
    browser.plots()
    stamp("classification")
    at(177)
    browser.click('[role="tab"]', "Régression")
    browser.wait_text("55,9 %")
    browser.plots()
    stamp("regression")
    at(202)
    stamp("fin")
    assert 180 <= marks["fin"] <= 240
    assert not browser.external and not browser.errors
    return {"passed": True, "resolution": [1366, 768], "seconds": marks,
            "method": "Parcours Chrome avec pauses de lecture programmées, sans narration enregistrée."}


def main():
    evidence_path = OUT / ("DEMO_REHEARSAL.json" if REHEARSAL else "FRONTEND_CHECKS.json")
    evidence = {"passed": False} if REHEARSAL else {"passed": False, "first_view_seconds": {}, "live_viewport": {}}
    log_name = "rehearsal-server.log" if REHEARSAL else "browser-server.log"
    with (OUT / log_name).open("w", encoding="utf-8") as log:
        server = subprocess.Popen([sys.executable, "-B", "-m", "streamlit", "run", "app/ai_winet.py",
                                   "--server.port", str(PORT)], cwd=ROOT, stdout=log, stderr=log, creationflags=FLAGS)
        try:
            until(lambda: fetch(BASE + "/_stcore/health") == b"ok", 40)
            with TemporaryDirectory(prefix="aiwinet-chrome-", ignore_cleanup_errors=True) as profile:
                chrome = subprocess.Popen([str(CHROME), "--headless=new", "--disable-background-networking",
                    "--no-first-run", f"--remote-debugging-port={DEBUG_PORT}", f"--user-data-dir={profile}",
                    "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost", "about:blank"],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=FLAGS)
                try:
                    tabs = until(lambda: json.loads(fetch(CDP + "/json/list")))
                    browser = Browser(next(tab["webSocketDebuggerUrl"] for tab in tabs if tab["type"] == "page"))
                    if REHEARSAL:
                        evidence = rehearse(browser)
                    else:
                        capture_pages(browser, evidence)
                        check_session(browser, evidence)
                        evidence["passed"] = True
                    browser.socket.close()
                finally:
                    chrome.terminate()
                    chrome.wait(timeout=10)
        finally:
            server.terminate()
            server.wait(timeout=10)
            evidence_path.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
