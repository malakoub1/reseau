"""Prépare l’archive source, puis recompile la copie extraite."""

from hashlib import file_digest
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


report = Path(__file__).resolve().parents[1]
repo = report.parents[1]
audit = report / "controle"
pdf = report / "AI-WiNet_Rapport_V4.pdf"
archive = report / "AI-WiNet_Projet_LaTeX_V4.zip"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


shutil.copyfile(repo / "app/redesign/assets/logo.svg", report / "logos/ai-winet.svg")
files = [report / name for name in ("main.tex", "preambule.tex", "bibliographie.tex")]
for folder, extensions in (("chapitres", {".tex"}), ("logos", {".pdf", ".png", ".svg"}),
                           ("figures", {".pdf", ".png"})):
    files.extend(path for path in (report / folder).rglob("*") if path.suffix in extensions and path.is_file())

with ZipFile(archive, "w", ZIP_DEFLATED) as zipped:
    for path in sorted(files):
        zipped.write(path, path.relative_to(report).as_posix())

with TemporaryDirectory(prefix="aiwinet-v4-archive-") as temp:
    work = Path(temp)
    with ZipFile(archive) as zipped:
        assert zipped.testzip() is None
        names = zipped.namelist()
        assert "main.tex" in names and all(not Path(name).is_absolute() and ".." not in Path(name).parts for name in names)
        zipped.extractall(work)
    for index in range(1, 4):
        cmd = ["pdflatex", "--disable-installer", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", "main.tex"]
        run = subprocess.run(cmd, cwd=work, capture_output=True, check=False)
        (audit / f"archive-pass-{index}.log").write_bytes(run.stdout + run.stderr)
        run.check_returncode()
    clean_log = (work / "main.log").read_bytes()
    for marker in (b"Overfull", b"Missing character", b"undefined references", b"undefined citations", b"multiply defined"):
        assert marker not in clean_log, marker
    subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "main.pdf", "texte.txt"], cwd=work, check=True)
    text = (work / "texte.txt").read_bytes()
    assert text == (audit / "v4/texte.txt").read_bytes()
    assert b"??" not in text
    pages = text.count(b"\x0c")

shutil.copyfile(audit / "build/main.pdf", pdf)
record = {"pages": pages, "archive_entries": len(files), "passes_depuis_archive": 3,
          "texte_identique": True, "pdf_sha256": digest(pdf), "zip_sha256": digest(archive)}
(audit / "livraison.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print(f"Archive vérifiée depuis un dossier temporaire. {pages} pages, {len(files)} fichiers.")
