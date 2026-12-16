"""Vérification Chrome locale de l'application auditée."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen
import websocket

root = Path(__file__).resolve().parents[2]
audit = root / "audit"
out = audit / "screenshots/originales"
out.mkdir(parents=True, exist_ok=True)
base = "http://127.0.0.1:8518"

def until(call, timeout=25):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            result = call()
            if result:
                return result
        except (OSError, ValueError):
            pass
        time.sleep(.08)
    raise RuntimeError("Délai navigateur dépassé")

class Browser:
    def __init__(self, address):
        self.ws = websocket.create_connection(address, suppress_origin=True, timeout=10)
        self.count = 0
        self.external = set()
        self.send("Network.enable")
        self.send("Network.setBlockedURLs", urls=["https://*"])

    def send(self, method, **params):
        self.count += 1
        self.ws.send(json.dumps(dict(id=self.count, method=method, params=params)))
        while True:
            message = json.loads(self.ws.recv())
            if message.get("method") == "Network.requestWillBeSent":
                url = message["params"]["request"]["url"]
                if url.startswith(("https://", "http://")) and not url.startswith(base):
                    self.external.add(url)
            if message.get("id") == self.count:
                if "error" in message:
                    raise RuntimeError(message)
                return message.get("result", {})

    def js(self, expression):
        return self.send("Runtime.evaluate", expression=expression, returnByValue=True)["result"].get("value")

    def has(self, phrase):
        return self.js(f"document.body.innerText.includes({json.dumps(phrase)})")

    def click(self, selector, phrase):
        until(lambda: self.js(f"""(() => {{
          const e=[...document.querySelectorAll({json.dumps(selector)})]
            .find(el=>el.textContent.trim()==={json.dumps(phrase)}&&!el.disabled);
          if (!e) return false; e.click(); return true;
        }})()"""))

    def shot(self, name):
        assert not self.js("!!document.querySelector('[data-testid=stException]')")
        assert self.js("document.documentElement.scrollWidth<=innerWidth+3")
        result = self.send("Page.captureScreenshot", format="png")
        (out / f"{name}.png").write_bytes(base64.b64decode(result["data"]))

def main():
    evidence = {"pages": [], "onglets": [], "transition": {}, "http": 0}
    chrome = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    with (audit / "evidence/serveur.log").open("w", encoding="utf-8") as log:
        start = time.perf_counter()
        server = subprocess.Popen([sys.executable, "-B", "-m", "streamlit", "run", "app/streamlit_app.py",
                                  "--server.port", "8518", "--server.headless", "true"],
                                  cwd=root, stdout=log, stderr=log, creationflags=flags)
        try:
            until(lambda: urlopen(base + "/_stcore/health", timeout=1).read() == b"ok", timeout=40)
            evidence["http"] = 200
            evidence["demarrage_http_s"] = round(time.perf_counter() - start, 4)
            with tempfile.TemporaryDirectory(prefix="aiwinet-audit-", ignore_cleanup_errors=True) as profile:
                process = subprocess.Popen([str(chrome), "--headless=new", "--disable-background-networking",
                    "--no-first-run", "--remote-debugging-port=9241", f"--user-data-dir={profile}",
                    "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost", "about:blank"],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
                try:
                    entries = until(lambda: json.load(urlopen("http://127.0.0.1:9241/json/list", timeout=1)))
                    browser = Browser(next(p["webSocketDebuggerUrl"] for p in entries if p["type"] == "page"))
                    for w, h in ((1920, 1080), (1366, 768)):
                        browser.send("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
                        for route, name, marker in [
                            ("command","Command Center","85,7 %"), ("analytics","Network Analytics","1 138"),
                            ("predictive","Predictive Intelligence","6 818,2"), ("xai","Explainable AI","Importance globale"),
                            ("replay","Live Replay","Prêt · 0/171"), ("evaluation","Scientific Evaluation","796 relevés"),
                        ]:
                            instant = time.perf_counter()
                            browser.send("Page.navigate", url=f"{base}/?page={route}")
                            until(lambda: browser.js(f"document.querySelector('h1')?.textContent.includes({json.dumps(name if route != 'command' else 'AI-WiNet')})"))
                            if route == "analytics":
                                marker = "relevés"
                            until(lambda: browser.has(marker))
                            if route in ("command","analytics","predictive","xai","evaluation"):
                                until(lambda: browser.js("[...document.querySelectorAll('.main-svg')].some(e=>e.getBoundingClientRect().width>10&&e.querySelector('.trace'))"))
                            time.sleep(.18)
                            browser.shot(f"{w}-{route}")
                            evidence["pages"].append({"route":route,"resolution":[w,h],"chargement_s":round(time.perf_counter()-instant,3),"marqueur":marker})
                            if w == 1920 and route in ("analytics","xai","evaluation"):
                                tabs = {"analytics":["Distributions","Corrélations","Statistiques"],
                                        "xai":["Explication locale"],
                                        "evaluation":["Classification","Régression","Validation–test","Figures et comptes rendus"]}[route]
                                for i, tab in enumerate(tabs,1):
                                    browser.click("[role=tab]",tab)
                                    until(lambda: browser.js(f"[...document.querySelectorAll('[role=tab]')].some(e=>e.textContent.trim()==={json.dumps(tab)}&&e.getAttribute('aria-selected')==='true')"))
                                    time.sleep(.35)
                                    file=f"1920-{route}-onglet-{i}"
                                    browser.shot(file)
                                    evidence["onglets"].append({"page":route,"onglet":tab,"capture":file})
                            if route == "replay":
                                for rank in range(967,975):
                                    browser.click("button","Avancer d’un relevé")
                                    until(lambda: browser.js(f"!!document.querySelector('[data-frame-root] [data-rank=\"{rank}\"] .main-svg')"))
                                    if rank in (967,972,973,974):
                                        body=browser.js("document.querySelector('[data-frame-root]').innerText")
                                        if rank in (972,973):
                                            assert ("7 121" in body and "0,926" in body and "ALERTE PRÉVENTIVE" in body) if rank==972 else ("10 582" in body and "Non applicable" in body and "FORTE UTILISATION OBSERVÉE" in body)
                                            evidence["transition"][f"{w}-{rank}"]=body
                                        browser.shot(f"{w}-replay-{rank}")
                    evidence["requetes_distantes"] = sorted(browser.external)
                    browser.ws.close()
                finally:
                    process.terminate()
                    process.wait(timeout=10)
        finally:
            (audit/"evidence/navigateur.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
            server.terminate()
            server.wait(timeout=10)

if __name__ == "__main__":
    main()
