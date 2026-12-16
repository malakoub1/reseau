"""Inventaire, reconstruction et micro-mesures sans écriture hors audit/."""
import ast
from collections import Counter
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import statistics
import sys
from time import perf_counter
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "audit" / "evidence"
sys.path.insert(0, str(ROOT))
import joblib
import numpy as np
import pandas as pd
import streamlit
import xgboost
from models.decision_engine import DecisionEngine
from models.explainability import LockedExplainer
from models.phase03_features import build_features, episode_table, episode_scores

def write(name, value):
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def read(rel):
    return json.loads((ROOT/rel).read_text(encoding="utf-8"))

def table(name, headers, rows):
    with (OUT/name).open("w", encoding="utf-8", newline="") as stream:
        writer=csv.writer(stream); writer.writerow(headers); writer.writerows(rows)

files = sorted(p for base in ("app","models","tests","notebooks","data","figures","results","report",".streamlit")
    for p in (ROOT/base).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
files += [p for p in ROOT.iterdir() if p.is_file()]
inventory = [(p.relative_to(ROOT).as_posix(), p.stat().st_size, digest(p)) for p in files]
table("inventaire_sha256.csv", ("fichier","octets","sha256"), inventory)
modules={}
for p in files:
    rel=p.relative_to(ROOT).as_posix()
    if p.suffix != ".py" or rel.startswith("report/"):
        continue
    tree=ast.parse(p.read_text(encoding="utf-8"))
    modules[rel] = {"classes": [n.name for n in tree.body if isinstance(n,ast.ClassDef)],
                    "fonctions": [{"nom": n.name, "ligne": n.lineno, "signature": ast.unparse(n.args),
                                   "doc": ast.get_docstring(n)} for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)],
                    "imports": [ast.unparse(n) for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom))]}
write("modules_ast.json", modules)
books=[]
for p in sorted((ROOT/"notebooks").glob("*.ipynb")):
    book=json.loads(p.read_text(encoding="utf-8"))
    cells=[c for c in book["cells"] if c["cell_type"]=="code"]
    books.append({"fichier":p.name,"sections":["".join(c["source"]).splitlines()[0] for c in book["cells"] if c["cell_type"]=="markdown" and c["source"]],
                  "cellules_code":len(cells),"compteurs":[c["execution_count"] for c in cells],
                  "sorties_erreur":sum(o["output_type"]=="error" for c in cells for o in c["outputs"])})
write("notebooks.json",books)
audit=read("results/phase08/final_checks.json")
expected=audit["audit_scientifique"]["fichiers_sha256_verifies"]
assert all(digest(ROOT/name)==value for name,value in expected.items())
manifest=read("results/phase04/final_model_manifest.json")
metadata=read("models/model_metadata.json")
raw=pd.read_csv(ROOT/"data/OAI_KPM_clean.csv")
ul=raw.prb_ul.to_numpy()
elapsed=raw.elapsed_seconds.to_numpy()
split=read("results/phase02/temporal_split.json")
names=metadata["modeles"]["classification"]["variables_ordonnees"]
assert names==metadata["modeles"]["regression"]["variables_ordonnees"] and len(names)==23
features=build_features(raw,names)
bench={}
def measure(name, count, fn):
    samples=[]
    for _ in range(count):
        start=perf_counter(); fn(); samples.append((perf_counter()-start)*1000)
    bench[name]={"n":count,"mediane_ms":statistics.median(samples),"p95_ms":float(np.quantile(samples,.95)),"unite":"ms"}

measure("lecture_csv",20,lambda:pd.read_csv(ROOT/"data/OAI_KPM_clean.csv"))
measure("chargement_moteur_avec_empreintes",8,DecisionEngine.load)
window=raw.iloc[947:968]
measure("variables_21_releves",40,lambda:build_features(window,names))
for task in ("classification","regression"):
    spec=manifest["modeles"][task]
    assert digest(ROOT/spec["chemin"])==spec["sha256_apres"]
    explainer=LockedExplainer(task)
    col="score_xgboost" if task=="classification" else "prevision_xgboost"
    export=pd.read_csv(ROOT/f"results/phase04/{task}_test_predictions.csv")
    x=features.loc[export.rang_origine,names]
    predictions=explainer.explain_batch(x).prediction
    np.testing.assert_array_equal(predictions,export[col].astype(predictions.dtype))
    origin=x.iloc[[0]]
    classifier=explainer.model.predict_proba if task=="classification" else explainer.model.predict
    measure(task+"_prediction_1_origine",80,lambda:classifier(origin))
    measure(task+"_prediction_et_treeshap_1_origine",60,lambda:explainer.explain_batch(origin))

engine=DecisionEngine.load()
times=[]
chosen={967,973,974,975,998,1006,1022,1075,1081,1083,1117}
scenarios={}
exports={task:pd.read_csv(ROOT/f"results/phase04/{task}_test_predictions.csv").set_index("rang_origine") for task in ("classification","regression")}
for rank in range(967,1138):
    hist=raw.iloc[rank-20:rank+1]
    start=perf_counter(); decision=engine.decide(hist,origin_rank=rank); times.append((perf_counter()-start)*1000)
    if rank in chosen:
        item=decision.to_dict()
        item["historique"]=[rank-20,rank]
        item["verite_archivee"]={task:json.loads(frame.loc[rank].to_json()) for task,frame in exports.items() if rank in frame.index}
        scenarios[str(rank)]=item
bench["decision_complete_replay"]={"n":len(times),"mediane_ms":statistics.median(times),"p95_ms":float(np.quantile(times,.95)),"unite":"ms"}
counts=Counter(d.etat for d in engine.journal())
assert dict(counts)=={k:v for k,v in audit["replay"]["etats"].items() if v}
notifications=sum(d.nouvelle_notification for d in engine.journal())
assert notifications==len(engine.incidents())==26
assert len(engine.journal())==171
alerts=exports["classification"].alerte_predite.to_numpy(dtype=bool)
episodes,_=episode_scores(exports["classification"].index.to_numpy(),alerts,episode_table(ul,967,1138,8005),elapsed,5)
assert (episodes["episodes_anticipes"],episodes["episodes_eligibles"])==(21,23)
write("scenarios.json",scenarios)
write("performances.json",{"machine":platform.platform(),"cpu":os.environ.get("PROCESSOR_IDENTIFIER",""),"threads_logiques":os.cpu_count(),
    "python":platform.python_version(),"streamlit":streamlit.__version__,"xgboost":xgboost.__version__,
    "methode":"perf_counter, processus local unique, répétitions sans garantie de cache froid, hors interface",
    "mesures":bench})
with ZipFile(ROOT/"AI-WiNet_Report_Resources.zip") as archive:
    assert archive.testzip() is None
    entries=len(archive.namelist())
write("scientifique.json",{"fichiers_inventories":len(inventory),"modules_inspectes":len(modules),
    "notebooks_inspectes":len(books),"archive_rapport_entrees":entries,"empreintes_scientifiques":len(expected),
    "predictions_concordantes":True,"replay":{"decisions":171,"etats":dict(counts),"incidents":26,"episodes_anticipes":21}})
