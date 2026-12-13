import json
import sys

import numpy as np
import pandas as pd
import pytest

from src.scripts.run_model_improvement_sweep import _constrained_champion, main
from src.scripts.run_operational_backtest import _composite_score
from src.scripts.run_score_alignment_blend_experiment import _objective, _passes_constraints


PERFECT = dict(pr_auc=1, f2=1, high_risk_capture=1, false_auto_clear=0, brier=0)
SWEEP = dict(pr_auc=1, roc_auc=1, opt_f2=1, capacity_high_risk_capture=1,
             capacity_false_auto_clear=0, brier=0, ece=0, allowed_champion=True)


def test_zero_error_is_best_in_every_selector():
    worse = dict(PERFECT, false_auto_clear=0.01, brier=0.01)
    assert _composite_score(dict(PERFECT, status="PASS")) == pytest.approx(0.8)
    assert _objective(PERFECT) == pytest.approx(0.75)
    assert _objective(PERFECT) > _objective(worse)
    assert _passes_constraints(PERFECT, worse) == (True, [])
    assert _passes_constraints(worse, PERFECT) == (False, ["brier", "false_auto_clear"])
    rows = [dict(SWEEP, model="base", capacity_false_auto_clear=.1, brier=.1, ece=.1),
            dict(SWEEP, model="perfect")]
    name, decisions = _constrained_champion(rows, [], "base")
    assert name == "perfect"
    assert decisions[1]["selection_score"] == pytest.approx(.65)
    assert not _constrained_champion(rows, [], "perfect")[1][0]["eligible"]


def test_missing_or_invalid_metrics_cannot_pass():
    for invalid in (None, np.nan, np.inf, True, -0.1, "0", 1.1):
        bad = dict(PERFECT, brier=invalid)
        assert not _passes_constraints(bad, PERFECT)[0]
        assert not _passes_constraints(PERFECT, bad)[0]
        with pytest.raises(ValueError, match="No eligible"):
            _constrained_champion([dict(SWEEP, model="base", ece=invalid)], [], "base")


def test_test_labels_do_not_choose_champion(tmp_path):
    with pytest.MonkeyPatch.context() as monkeypatch:
        _check_holdout(tmp_path, monkeypatch)


def _check_holdout(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    n = 480
    index = np.arange(n)
    frame = pd.DataFrame({
        "case_id": index, "source_dataset": "cfpb", "case_type": "payment",
        "event_time": pd.date_range("2023-01-01", periods=n, freq="min"),
        "route_label": "review", "risk_label": index % 3 == 0,
        "text": np.where(index % 3 == 0, "review transfer", "normal purchase"),
        "amount": index % 19,
    })
    monkeypatch.setattr(sys, "argv", ["sweep", "--external-root", str(tmp_path),
                                    "--input-csv", "cases.csv", "--n-thresholds", "5"])
    def run():
        frame.to_csv("cases.csv", index=False)
        main()
        return json.loads((tmp_path / "reports/model_improvement_sweep_metrics.json").read_text())
    first = run()
    frame.loc[360:, "risk_label"] = ~frame.loc[360:, "risk_label"]
    second = run()
    for key in ("constrained_champion", "constrained_champion_selection", "validation_metrics"):
        assert first[key] == second[key]
    assert first["champion_metrics"]["pr_auc"] != second["champion_metrics"]["pr_auc"]
