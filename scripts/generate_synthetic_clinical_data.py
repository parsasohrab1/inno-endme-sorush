"""Generate deterministic, wholly fictional EndoMind 360 test data.

Outputs are engineering fixtures, not clinical evidence or reference ranges.
No real people, identifiers, or clinical records are used.
Run: python scripts/generate_synthetic_clinical_data.py --patients 250 --seed 360
"""
from __future__ import annotations
import argparse, csv, json, random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "synthetic"
OUT.mkdir(parents=True, exist_ok=True)

def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--patients", type=int, default=250)
    parser.add_argument("--seed", type=int, default=360)
    args = parser.parse_args()
    if args.patients < 10:
        raise SystemExit("--patients must be at least 10")
    rng = random.Random(args.seed)
    cohort, visits, cgm, events = [], [], [], []
    start = date(2025, 1, 1)
    for n in range(args.patients):
        pid = f"SYN-{n+1:05d}"
        age = rng.randint(18, 79)
        sex = rng.choice(["female", "male"])
        height = round(rng.uniform(150, 195), 1)
        weight0 = round(rng.uniform(52, 125), 1)
        waist0 = round(rng.uniform(68, 128), 1)
        bmi0 = round(weight0 / (height/100)**2, 1)
        cohort.append({
            "synthetic_patient_id": pid, "is_synthetic": True,
            "age_years": age, "sex_at_birth": sex, "height_cm": height,
            "baseline_weight_kg": weight0, "baseline_waist_cm": waist0,
            "baseline_bmi": bmi0, "cohort_seed": args.seed,
            "data_notice": "Fictional engineering fixture; not a real patient."
        })
        hba1c = round(rng.uniform(4.8, 10.2), 1)
        tsh = round(rng.uniform(0.15, 8.0), 2)
        ft4 = round(rng.uniform(0.65, 2.0), 2)
        ft3 = round(rng.uniform(2.0, 4.8), 2)
        prolactin = round(rng.uniform(3, 35), 1)
        testosterone = round(rng.uniform(10, 850) if sex == "male" else rng.uniform(5, 90), 1)
        for v in range(6):
            observed = start + timedelta(days=30*v + rng.randint(0, 5))
            weight = round(weight0 + (v * rng.uniform(-0.45, 0.35)), 1)
            bmi = round(weight / (height/100)**2, 1)
            # Simulated repeated measurements are deliberately noisy and are not disease labels.
            a1c = round(max(4.0, min(13.0, hba1c + rng.gauss(0, 0.18) - v*0.015)), 1)
            glucose = round(max(55, min(300, 85 + (a1c-5.2)*23 + rng.gauss(0, 16))), 1)
            visits.append({
                "synthetic_patient_id": pid, "visit_index": v+1,
                "observed_date": observed.isoformat(), "weight_kg": weight,
                "height_cm": height, "bmi": bmi, "waist_cm": round(waist0 + (weight-weight0)*0.7, 1),
                "hba1c_percent": a1c, "fasting_glucose_mg_dl": glucose,
                "tsh_miu_l": round(max(0.01, tsh+rng.gauss(0, 0.18)), 2),
                "ft4_ng_dl": round(max(0.2, ft4+rng.gauss(0, 0.06)), 2),
                "ft3_pg_ml": round(max(0.5, ft3+rng.gauss(0, 0.12)), 2),
                "prolactin_ng_ml": round(max(0.1, prolactin+rng.gauss(0, 1.2)), 1),
                "testosterone_ng_dl": round(max(0.1, testosterone+rng.gauss(0, max(1, testosterone*0.025))), 1),
                "total_cholesterol_mg_dl": round(rng.uniform(130, 280), 1),
                "hdl_mg_dl": round(rng.uniform(28, 85), 1),
                "triglycerides_mg_dl": round(rng.uniform(45, 320), 1),
                "source_type": "synthetic", "is_synthetic": True
            })
            events.append({
                "synthetic_patient_id": pid, "event_date": observed.isoformat(),
                "module": rng.choice(["EndoLab AI","GlycoAI","Thyroid AI","Metabolic Twin","Obesity Intelligence","HormoneTrack","Clinical Copilot","Patient 360","Doctor Analytics","Research Data"]),
                "event_type": rng.choice(["data_quality_review","trend_review","summary_generated","clinician_review_pending"]),
                "status": "simulated_only", "is_synthetic": True
            })
        # 14 days x 4 readings/day: synthetic CGM-like series, not a validated CGM dataset.
        for day in range(14):
            for slot, hour in enumerate((0, 6, 12, 18)):
                stamp = start + timedelta(days=30*5 + day)
                cgm.append({
                    "synthetic_patient_id": pid,
                    "timestamp": f"{stamp.isoformat()}T{hour:02d}:00:00Z",
                    "glucose_mg_dl": round(max(45, min(350, 105+(hba1c-5.5)*16+rng.gauss(0, 22))), 1),
                    "source_type": "synthetic_cgm_like", "is_synthetic": True
                })
    write_csv(OUT / "synthetic_cohort.csv", cohort)
    write_csv(OUT / "synthetic_longitudinal_observations.csv", visits)
    write_csv(OUT / "synthetic_cgm_readings.csv", cgm)
    write_csv(OUT / "synthetic_module_events.csv", events)
    manifest = {
        "dataset_id": "endomind360_synthetic_v1", "source_type": "synthetic",
        "is_real_patient_data": False, "seed": args.seed, "patients": args.patients,
        "visits": len(visits), "cgm_like_readings": len(cgm), "module_events": len(events),
        "generated_files": ["synthetic_cohort.csv","synthetic_longitudinal_observations.csv","synthetic_cgm_readings.csv","synthetic_module_events.csv"],
        "module_coverage": ["EndoLab AI","GlycoAI","Thyroid AI","Metabolic Twin","Obesity Intelligence","HormoneTrack","Clinical Copilot","Patient 360","Doctor Analytics","Research Data"],
        "notice": "All rows are fictional, deterministic engineering fixtures. Not for clinical inference, model efficacy claims, diagnosis, or treatment."
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    main()
