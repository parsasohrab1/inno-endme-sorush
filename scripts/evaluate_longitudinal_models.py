"""Temporal-holdout research evaluation for four EndoMind modules.

GlycoAI uses the public BIG IDEAs CGM data. Thyroid AI, Metabolic Twin and
HormoneTrack accept an authorized, de-identified clinical export in the
documented long format. No synthetic data is used for reported metrics.
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CGM = ROOT / "data/real/big_ideas_cgm/cgm_readings.csv"
CLINICAL = ROOT / "data/real/authorized_clinical/longitudinal_measurements.csv"
OUT = ROOT / "data/real/model_evaluation"
OUT.mkdir(parents=True, exist_ok=True)


def parse_date(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00").replace(" ", "T"))


def linear_forecast(points: list[tuple[float, float]], target_x: float) -> float:
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0:
        return ys[-1]
    slope = sum((x - mx) * (y - my) for x, y in points) / denom
    return my + slope * (target_x - mx)


def evaluate_series(series: dict[str, list[tuple[datetime, float]]], horizon_points: int = 1):
    errors = []
    subjects = 0
    for _, values in series.items():
        values = sorted(values, key=lambda x: x[0])
        if len(values) < 8:
            continue
        split = max(4, int(len(values) * 0.8))
        if split >= len(values):
            continue
        train = values[:split]
        test = values[split:]
        origin = train[0][0]
        train_xy = [((dt - origin).total_seconds() / 86400.0, val) for dt, val in train]
        test_xy = [((dt - origin).total_seconds() / 86400.0, val) for dt, val in test]
        # Incremental OLS sufficient statistics: O(1) per held-out point,
        # while ensuring each prediction sees only earlier observations.
        n = float(len(train_xy))
        sx = sum(x for x, _ in train_xy)
        sy = sum(y for _, y in train_xy)
        sxx = sum(x * x for x, _ in train_xy)
        sxy = sum(x * y for x, y in train_xy)
        for x, actual in test_xy:
            denom = n * sxx - sx * sx
            if n < 4 or abs(denom) < 1e-12:
                predicted = sy / n if n else actual
            else:
                slope = (n * sxy - sx * sy) / denom
                intercept = (sy - slope * sx) / n
                predicted = intercept + slope * x
            errors.append((actual - predicted, actual))
            n += 1
            sx += x
            sy += actual
            sxx += x * x
            sxy += x * actual
        if test_xy:
            subjects += 1
    if not errors:
        return {"subjects_evaluated": 0, "observations_evaluated": 0,
                "mae": None, "rmse": None, "status": "insufficient_authorized_data"}
    mae = sum(abs(e) for e, _ in errors) / len(errors)
    rmse = math.sqrt(sum(e * e for e, _ in errors) / len(errors))
    return {"subjects_evaluated": subjects, "observations_evaluated": len(errors),
            "mae": round(mae, 4), "rmse": round(rmse, 4),
            "status": "research_temporal_holdout_only"}


def load_cgm():
    series = defaultdict(list)
    if not CGM.exists():
        return series
    with CGM.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                series[row["participant_id"]].append(
                    (parse_date(row["timestamp"]), float(row["glucose_mg_dl"])))
            except (KeyError, ValueError):
                continue
    return series


def load_clinical():
    series = defaultdict(list)
    if not CLINICAL.exists():
        return series
    with CLINICAL.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"subject_id", "observed_at", "analyte", "value", "unit", "source_type"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise SystemExit(f"Clinical export must contain: {', '.join(sorted(required))}")
        for row in reader:
            if row.get("source_type") != "authorized_clinical_deidentified":
                continue
            if str(row.get("is_synthetic", "")).lower() in {"true", "1", "yes"}:
                continue
            try:
                key = (row["subject_id"], row["analyte"].strip().upper(), row["unit"].strip())
                series[key].append((parse_date(row["observed_at"]), float(row["value"])))
            except (ValueError, KeyError):
                continue
    return series


def main():
    cgm = load_cgm()
    cgm_metrics = evaluate_series(cgm)
    clinical = load_clinical()
    module_rules = {
        "Thyroid AI": {"TSH", "FT4", "FREE T4"},
        "Metabolic Twin": {"WEIGHT", "WEIGHT_KG", "BMI", "WAIST", "WAIST_CM"},
        "HormoneTrack": {"TESTOSTERONE", "TOTAL TESTOSTERONE", "ESTRADIOL",
                         "PROLACTIN", "CORTISOL", "LH", "FSH", "SHBG"}
    }
    module_metrics = {}
    for module, analytes in module_rules.items():
        selected = {f"{subject}|{analyte}|{unit}": points
                    for (subject, analyte, unit), points in clinical.items()
                    if analyte in analytes}
        module_metrics[module] = evaluate_series(selected)
    report = {
        "evaluation_type": "temporal_holdout_research_not_clinical_validation",
        "synthetic_data_excluded": True,
        "GlycoAI": {"source": "BIG IDEAs PhysioNet CGM", "target": "next-observation trend baseline",
                    "metrics": cgm_metrics},
        **module_metrics,
        "clinical_data_present": CLINICAL.exists(),
        "clinical_input_file": str(CLINICAL.relative_to(ROOT)),
        "notice": "Metrics are research baselines only. No treatment or diagnostic use. Subject-level split, external validation and clinical review are still required."
    }
    (OUT / "evaluation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
