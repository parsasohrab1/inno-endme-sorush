"""Download public research datasets; no patient-identifiable data is added.
Sources: UCI ML Repository datasets 102 (Thyroid Disease) and 17 (Pima Indians Diabetes).
Run: python scripts/download_public_datasets.py
"""
from pathlib import Path
import json
import hashlib
import pandas as pd
from ucimlrepo import fetch_ucirepo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "real"
OUT.mkdir(parents=True, exist_ok=True)

DATASETS = [
    {"id": 102, "slug": "uci_thyroid_disease", "name": "Thyroid Disease", "citation": "Quinlan, R. (1986). Thyroid Disease. UCI Machine Learning Repository. https://doi.org/10.24432/C5D010", "license": "CC BY 4.0"},
    {"id": 17, "slug": "uci_pima_diabetes", "name": "Pima Indians Diabetes", "citation": "UCI Machine Learning Repository, Pima Indians Diabetes Database, dataset 17.", "license": "See source repository terms; retain attribution."},
]
manifest = []
for item in DATASETS:
    dataset = fetch_ucirepo(id=item["id"])
    frame = pd.concat([dataset.data.features, dataset.data.targets], axis=1)
    frame.columns = [str(c).strip().replace(" ", "_") for c in frame.columns]
    path = OUT / f'{item["slug"]}.csv'
    frame.to_csv(path, index=False)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest.append({**item, "file": path.name, "rows": int(len(frame)), "columns": int(len(frame.columns)), "sha256": digest, "downloaded_at_utc": pd.Timestamp.utcnow().isoformat(), "source_url": f'https://archive.ics.uci.edu/dataset/{item["id"]}'})
    print(f'{item["name"]}: {len(frame)} rows x {len(frame.columns)} columns -> {path}')
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Manifest written: {OUT / 'manifest.json'}")
