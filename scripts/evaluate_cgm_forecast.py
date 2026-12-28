"""Research-only, participant-held-out CGM forecasting benchmark.

No clinical inference or treatment advice. A fold never trains on its test
participant. Report only aggregate metrics and dataset provenance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/real/big_ideas_cgm"
OUT = ROOT / "docs/validation/cgm_forecast_evidence.json"
HISTORY = 7  # current glucose and six 5-minute lags
HORIZON = 6  # 30 minutes ahead
SOURCE = "BIG_IDEAS_PhysioNet_1.1.3"
PUBLISHER_CHECKSUMS = ROOT / "docs/validation/big_ideas_cgm_sha256.txt"


def load_verified(data_dir: Path):
    manifest = json.loads((data_dir / "manifest.json").read_text())
    path = data_dir / "cgm_readings.csv"
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    if (manifest.get("dataset_id") != "PHYSIONET_BIG_IDEAS_CGM_1_1_3"
            or manifest.get("is_synthetic") is not False
            or manifest.get("normalized_sha256") != checksum):
        raise ValueError("Unexpected source, synthetic data, or mismatched checksum")
    publisher = {
        Path(filename).name: digest for digest, filename in
        (line.split() for line in PUBLISHER_CHECKSUMS.read_text().splitlines())
    }
    if len(publisher) != 17:
        raise ValueError("Incomplete pinned publisher checksum list")
    if set(manifest["participants_downloaded"]) != {f"{i:03d}" for i in range(1, 17)}:
        raise ValueError("Complete 16-participant release is required")
    for filename, digest in publisher.items():
        if hashlib.sha256((data_dir / filename).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Publisher SHA-256 mismatch: {filename}")
    if {r["file"]: r["sha256"] for r in manifest["raw_files"]} != {
        name: digest for name, digest in publisher.items() if name.startswith("Dexcom_")
    }:
        raise ValueError("Raw-file manifest disagrees with publisher")
    data = pd.read_csv(path, dtype={"participant_id": str, "is_synthetic": str})
    if not ((data["source_dataset"] == SOURCE)
            & (data["source_type"] == "real_public_deidentified_CGM")
            & (data["event_type"] == "EGV")
            & (data["is_synthetic"].str.lower() == "false")).all():
        raise ValueError("Non-public-research or non-EGV row in normalized CGM")
    if len(data) != manifest["readings"]:
        raise ValueError("Reading count disagrees with manifest")
    return data, manifest


def windows(data: pd.DataFrame):
    """Build lag windows with no gap filling and no cross-participant windows.

    Drop all duplicate timestamps (rather than choosing an ambiguous value).
    Allow ±30 seconds per nominal five-minute interval and ±60 seconds for
    the target horizon; exclude missing or out-of-range values.
    """
    data = data.copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"], errors="raise")
    data["glucose_mg_dl"] = pd.to_numeric(data["glucose_mg_dl"], errors="raise")
    X, y, groups = [], [], []
    for pid, rows in data.groupby("participant_id"):
        rows = rows.sort_values("timestamp")
        rows = rows[~rows["timestamp"].duplicated(keep=False)]
        time = rows["timestamp"].to_numpy(dtype="datetime64[s]").astype(np.int64)
        g = rows["glucose_mg_dl"].to_numpy(float)
        for i in range(HISTORY - 1, len(g) - HORIZON):
            start, end = i - HISTORY + 1, i + HORIZON
            segment = g[start:end + 1]
            dt = np.diff(time[start:end + 1])
            if (not np.isfinite(segment).all() or np.any((segment < 20) | (segment > 600))
                    or np.any((dt < 270) | (dt > 330))
                    or abs(time[end] - time[i] - 1800) > 60):
                continue
            lags = g[start:i + 1]
            X.append(lags)
            y.append(g[end])
            groups.append(pid)
    return np.asarray(X, dtype=float).reshape(-1, HISTORY), np.asarray(y), np.asarray(groups)


def evaluate(X, y, groups):
    subjects = np.unique(groups)
    if len(subjects) < 3:
        raise ValueError("At least three independent participants required")
    records = {}
    counts = []
    with threadpool_limits(limits=1):
        for pid in subjects:
            train, test = groups != pid, groups == pid
            assert np.intersect1d(groups[train], groups[test]).size == 0
            xt, yt = X[test], y[test]
            # Models and hyperparameters fixed before evaluating any test fold.
            models = {
                "ridge": make_pipeline(StandardScaler(), Ridge(alpha=10.0)),
                "hist_gradient_boosting": HistGradientBoostingRegressor(
                    max_iter=100, max_leaf_nodes=15, l2_regularization=1.0,
                    early_stopping=False, random_state=360),
            }
            predictions = {"persistence": xt[:, -1]}
            for name, model in models.items():
                model.fit(X[train], y[train])
                predictions[name] = model.predict(xt)
            counts.append(int(test.sum()))
            for name, pred in predictions.items():
                errors = pred - yt
                records.setdefault(name, []).append([
                    np.mean(np.abs(errors)), np.sqrt(np.mean(errors ** 2))
                ])
    rng = np.random.default_rng(360)
    idx = rng.integers(0, len(subjects), (4000, len(subjects)))
    base = np.asarray(records["persistence"])[:, 0]
    metrics = {}
    for name, values in records.items():
        v = np.asarray(values)
        d = v[:, 0] - base
        interval = np.quantile(d[idx].mean(axis=1), [.025, .975])
        metrics[name] = {
            "participant_macro_mae_mg_dl": round(float(v[:, 0].mean()), 6),
            "participant_macro_rmse_mg_dl": round(float(v[:, 1].mean()), 6),
            "mae_range_mg_dl": [round(float(v[:, 0].min()), 6), round(float(v[:, 0].max()), 6)],
            "paired_mae_difference_vs_persistence": round(float(d.mean()), 6),
            "exploratory_subject_bootstrap_95pct_ci": [round(float(x), 6) for x in interval],
            "participants_better_than_persistence": int((d < 0).sum()),
        }
    return {
        "participants_evaluated": int(len(subjects)),
        "eligible_windows": int(len(y)),
        "windows_per_participant_min_max": [min(counts), max(counts)],
        "metrics": metrics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    data, manifest = load_verified(args.data_dir)
    X, y, groups = windows(data)
    if set(groups) != set(manifest["participants_downloaded"]):
        raise ValueError("One or more downloaded participants have no usable windows")
    report = {
        "status": "research_internal_participant_holdout",
        "clinical_use": False,
        "trl5_demonstrated": False,
        "data": {
            "doi": manifest["doi"], "source_url": manifest["source_url"],
            "license": manifest["license"], "normalized_sha256": manifest["normalized_sha256"],
            "raw_files_sha256": {x["file"]: x["sha256"] for x in manifest["raw_files"]},
            "readings": len(data), "is_synthetic": False,
            "publisher_checksum_verified": True,
        },
        "method": {
            "split": "leave_one_participant_out",
            "horizon_minutes": 30, "history_minutes": 30,
            "model_selection": "fixed_hyperparameters_no_test_tuning",
            "aggregation": "equal_weight_per_participant",
            "bootstrap": "4000 paired participant resamples; exploratory only",
            "sklearn_version": sklearn.__version__, "numpy_version": np.__version__,
            "pandas_version": pd.__version__,
        },
        **evaluate(X, y, groups),
        "limitations": [
            "Small high-normal/prediabetes cohort; not a diabetes treatment cohort.",
            "Overlapping windows; participants, not windows, are bootstrap units.",
            "Internal participant holdout only; no external cohort or clinical workflow validation.",
            "CGM forecast of sensor measurements, no clinical thresholds or dosing recommendations.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
