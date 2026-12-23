"""Réexporte les figures SVG dont les libellés peuvent être francisés."""

import base64
import importlib.util
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree


report = Path(__file__).resolve().parents[1]
repo = report.parents[1]
source_dir = repo / "figures"
text_node = re.compile(r"(<text\b[^>]*>)([^<]*)(</text>)")
decimal = re.compile(r"(?<=\d)\.(?=\d)")
translations = {"log-odds": "logit", "du replay": "du rejeu"}

checks_path = repo / "results/frontend_redesign/check_browser.py"
spec = importlib.util.spec_from_file_location("browser_checks", checks_path)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
port = 9257
checks.CDP = f"http://127.0.0.1:{port}"


def localize(match):
    opening, label, closing = match.groups()
    label = decimal.sub(",", label)
    for original, translated in translations.items():
        label = label.replace(original, translated)
    return opening + label + closing


def export(browser):
    changed = []
    sources = sorted(source_dir.rglob("*.svg"))
    browser.send("Page.enable")
    for path in sources:
        original = path.read_text(encoding="utf-8")
        updated = text_node.sub(localize, original)
        if original == updated:
            continue
        assert text_node.sub(r"\1\3", original) == text_node.sub(r"\1\3", updated)
        _, _, width, height = ElementTree.fromstring(updated).attrib["viewBox"].split()
        svg = updated[updated.index("<svg"):]
        html = (
            f'<meta charset="utf-8"><style>@page {{size:{width}px {height}px;margin:0}}'
            f'html,body{{margin:0}} svg{{width:{width}px;height:{height}px;display:block}}</style>{svg}'
        )
        data_uri = base64.b64encode(html.encode()).decode()
        browser.send("Page.navigate", url=f"data:text/html;base64,{data_uri}")
        checks.until(lambda: browser.js("document.readyState === 'complete' && !!document.querySelector('svg')"))
        pdf = browser.send("Page.printToPDF", preferCSSPageSize=True, printBackground=True)["data"]
        relative = path.relative_to(source_dir)
        target = report / "figures/scientifiques" / relative.with_suffix(".pdf")
        target.write_bytes(base64.b64decode(pdf))
        changed.append(relative.as_posix())
    return {"sources_examinees": len(sources), "figures_localisees": len(changed), "fichiers_svg": changed}


with TemporaryDirectory(prefix="aiwinet-v5-figures-", ignore_cleanup_errors=True) as profile:
    chrome = subprocess.Popen(
        [str(checks.CHROME), "--headless=new", "--disable-background-networking", "--no-first-run",
         f"--remote-debugging-port={port}", f"--user-data-dir={profile}",
         "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=checks.FLAGS,
    )
    try:
        pages = checks.until(lambda: json.loads(checks.fetch(checks.CDP + "/json/list")))
        browser = checks.Browser(next(page["webSocketDebuggerUrl"] for page in pages if page["type"] == "page"))
        try:
            result = export(browser)
        finally:
            browser.socket.close()
    finally:
        chrome.terminate()
        chrome.wait(timeout=10)

(report / "controle/figures.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f'{result["figures_localisees"]} PDF localises sur {result["sources_examinees"]} SVG.')
