"""Download and normalize the openly licensed BIG IDEAs Dexcom CGM research data.

Only the small Dexcom glucose files and demographics are downloaded (not the
34 GB wearable archive). This is real, de-identified research data, not a
clinical-site feed and not a representative diabetes treatment cohort.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from pathlib import Path
from datetime import datetime
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "real" / "big_ideas_cgm"
BASE = "https://physionet.org/files/big-ideas-glycemic-wearable/1.1.3"
DATASET_URL = "https://physionet.org/content/big-ideas-glycemic-wearable/1.1.3/"
LICENSE = "Open Data Commons Attribution License v1.0"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(session: requests.Session, url: str, path: Path) -> None:
    errors = []
    candidates = [url]
    if url.startswith("https://physionet.org/files/"):
        object_key = url.split("/files/", 1)[1]
        aws_url = "https://physionet-open.s3.us-east-1.amazonaws.com/" + object_key
        candidates = [aws_url, url]
    for candidate in candidates:
        try:
            response = session.get(candidate, timeout=90)
            response.raise_for_status()
            if not response.content:
                raise RuntimeError("empty response")
            path.write_bytes(response.content)
            return
        except Exception as exc:
            errors.append(f"{candidate}: {exc}")
    raise RuntimeError("All public PhysioNet/AWS mirrors failed: " + " | ".join(errors))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--participants", default="all",
                        help="all or comma-separated IDs 001..016")
    args = parser.parse_args()
    ids = [f"{i:03d}" for i in range(1, 17)] if args.participants == "all" else [
        x.strip().zfill(3) for x in args.participants.split(",") if x.strip()
    ]
    if not ids or any(x not in {f"{i:03d}" for i in range(1, 17)} for x in ids):
        raise SystemExit("Participant IDs must be 001..016")
    OUT.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    retry = Retry(total=6, connect=6, read=6, backoff_factor=1.5,
                  status_forcelist=(429, 500, 502, 503, 504),
                  allowed_methods=frozenset(["GET"]))
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers["User-Agent"] = "EndoMind360-research-data-acquisition/1.0"
    demo_path = OUT / "Demographics.csv"
    if not demo_path.exists():
        download(session, f"{BASE}/Demographics.csv", demo_path)
    demographics = {}
    with demo_path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            pid = str(row.get("ID", row.get("Participant", ""))).strip().zfill(3)
            if pid:
                demographics[pid] = row

    normalized = OUT / "cgm_readings.csv"
    raw_files = []
    count = 0
    with normalized.open("w", newline="", encoding="utf-8") as output:
        fields = ["participant_id", "timestamp", "glucose_mg_dl", "event_type",
                  "source_dataset", "source_type", "is_synthetic"]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for pid in ids:
            raw = OUT / f"Dexcom_{pid}.csv"
            if not raw.exists():
                download(session, f"{BASE}/{pid}/Dexcom_{pid}.csv", raw)
            time.sleep(0.35)
            raw_files.append({
                "file": raw.name, "sha256": sha256(raw),
                "source_url": f"{BASE}/{pid}/Dexcom_{pid}.csv"
            })
            with raw.open(newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    event = (row.get("Event Type") or "").strip()
                    stamp = (row.get("Timestamp (YYYY-MM-DDThh:mm:ss)") or "").strip()
                    glucose = (row.get("Glucose Value (mg/dL)") or "").strip()
                    if event != "EGV" or not stamp or not glucose:
                        continue
                    try:
                        value = float(glucose)
                        datetime.fromisoformat(stamp.replace(" ", "T"))
                    except (ValueError, TypeError):
                        continue
                    if not 20 <= value <= 600:
                        continue
                    writer.writerow({
                        "participant_id": pid, "timestamp": stamp,
                        "glucose_mg_dl": value, "event_type": event,
                        "source_dataset": "BIG_IDEAS_PhysioNet_1.1.3",
                        "source_type": "real_public_deidentified_CGM",
                        "is_synthetic": "false"
                    })
                    count += 1

    manifest = {
        "dataset_id": "PHYSIONET_BIG_IDEAS_CGM_1_1_3",
        "name": "BIG IDEAs Lab Glycemic Variability and Wearable Device Data",
        "source_type": "real_public_deidentified_CGM",
        "is_real_patient_data": True,
        "is_synthetic": False,
        "source_url": DATASET_URL,
        "doi": "10.13026/aw6y-fc44",
        "license": LICENSE,
        "device": "Dexcom G6",
        "sampling_interval_minutes": 5,
        "participants_downloaded": ids,
        "participants_total_in_source": 16,
        "readings": count,
        "normalized_file": "cgm_readings.csv",
        "normalized_sha256": sha256(normalized),
        "raw_files": raw_files,
        "demographics_file": "Demographics.csv",
        "modules": ["GlycoAI", "Metabolic Twin", "Research Data"],
        "cohort_limitations": [
            "16 participants with high-normal glycemia or prediabetes, not a type 1/type 2 diabetes treatment cohort.",
            "Approximately 8-10 days per participant; small sample and limited follow-up.",
            "Dates are shifted for de-identification.",
            "Research use only; no treatment recommendations or clinical validation."
        ],
        "citation": "Cho P, Kim J, Bent B, Dunn J. BIG IDEAs Lab Glycemic Variability and Wearable Device Data, v1.1.3. PhysioNet, 2026. doi:10.13026/aw6y-fc44."
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"participants": len(ids), "readings": count,
                      "output": str(normalized), "manifest": str(OUT / "manifest.json")}, indent=2))


if __name__ == "__main__":
    main()
