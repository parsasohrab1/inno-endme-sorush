"""Download public research datasets and produce provenance manifests.
Run: python scripts/download_public_datasets.py
No identifiable patient data is added.
"""
from pathlib import Path
from io import BytesIO
import json
import hashlib
import zipfile
import requests
import pandas as pd
from ucimlrepo import fetch_ucirepo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "real"
OUT.mkdir(parents=True, exist_ok=True)
manifest = []

# UCI Thyroid Disease (ID 102): use the official downloadable archive because
# this legacy collection is not exposed by ucimlrepo's tabular import endpoint.
url = "https://archive.ics.uci.edu/static/public/102/thyroid+disease.zip"
response = requests.get(url, timeout=90)
response.raise_for_status()
archive = zipfile.ZipFile(BytesIO(response.content))
candidates = [n for n in archive.namelist() if n.lower().endswith("hypothyroid.data")]
if not candidates:
    candidates = [n for n in archive.namelist() if n.lower().endswith(".data")]
if not candidates:
    raise RuntimeError(f"No thyroid .data file found in official UCI archive: {archive.namelist()[:20]}")
member = candidates[0]
frame = pd.read_csv(BytesIO(archive.read(member)), header=None, na_values=["?", ""])
frame.columns = [f"feature_{i:02d}" for i in range(1, len(frame.columns))] + ["target"]
path = OUT / "uci_thyroid_disease.csv"
frame.to_csv(path, index=False)
manifest.append({
    "id": 102, "slug": "uci_thyroid_disease", "name": "Thyroid Disease",
    "citation": "Quinlan, R. (1986). Thyroid Disease. UCI Machine Learning Repository. https://doi.org/10.24432/C5D010",
    "license": "CC BY 4.0", "source_url": "https://archive.ics.uci.edu/dataset/102/thyroid+disease",
    "source_member": member, "file": path.name, "rows": int(len(frame)), "columns": int(len(frame.columns)),
    "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
})
print(f"Thyroid Disease: {len(frame)} rows x {len(frame.columns)} columns")

# UCI Pima Indians Diabetes (ID 17).
dataset = fetch_ucirepo(id=17)
diabetes = pd.concat([dataset.data.features, dataset.data.targets], axis=1)
diabetes.columns = [str(c).strip().replace(" ", "_") for c in diabetes.columns]
path = OUT / "uci_pima_diabetes.csv"
diabetes.to_csv(path, index=False)
manifest.append({
    "id": 17, "slug": "uci_pima_diabetes", "name": "Pima Indians Diabetes",
    "citation": "UCI Machine Learning Repository, Pima Indians Diabetes Database, dataset 17.",
    "license": "See source repository terms; retain attribution.",
    "source_url": "https://archive.ics.uci.edu/dataset/17/pima+indians+diabetes",
    "file": path.name, "rows": int(len(diabetes)), "columns": int(len(diabetes.columns)),
    "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
})
print(f"Pima Diabetes: {len(diabetes)} rows x {len(diabetes.columns)} columns")

(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Manifest written: {OUT / 'manifest.json'}")
