"""Synthetic engineering fixtures; not used for evidence metrics."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evaluate_cgm_forecast import evaluate, windows


def make_data():
    rows = []
    for i, pid in enumerate(("001", "002", "003")):
        t = pd.date_range("2020-01-01", periods=35, freq="5min")
        for j, stamp in enumerate(t):
            rows.append((pid, stamp, 90 + i + j))
    return pd.DataFrame(rows, columns=["participant_id", "timestamp", "glucose_mg_dl"])


def test_lag_and_target_horizon():
    X, y, groups = windows(make_data())
    assert len(X) == 23 * 3
    assert np.all(y - X[:, -1] == 6)
    assert np.all(X[:, -1] - X[:, 0] == 6)
    assert set(groups) == {"001", "002", "003"}


def test_missing_sample_never_bridged():
    data = make_data()
    data = data.drop(index=15)
    X, y, groups = windows(data)
    assert np.all(y - X[:, -1] == 6)
    assert np.sum(groups == "001") < 23
    assert np.sum(groups == "002") == 23


def test_duplicates_are_excluded():
    data = make_data()
    data = pd.concat([data, data.iloc[[15]]])
    X, y, groups = windows(data)
    assert np.sum(groups == "001") < 23


def test_group_holdout_metrics():
    X, y, groups = windows(make_data())
    results = evaluate(X, y, groups)
    assert results["participants_evaluated"] == 3
    assert results["metrics"]["persistence"]["participant_macro_mae_mg_dl"] == 6
    assert results["metrics"]["persistence"]["paired_mae_difference_vs_persistence"] == 0
    assert np.isfinite(results["metrics"]["ridge"]["participant_macro_mae_mg_dl"])
