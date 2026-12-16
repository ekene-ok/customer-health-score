"""Checks that the results reproduce and that the README quotes them correctly."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def run(script):
    subprocess.run([sys.executable, str(ROOT / "scripts" / script)], check=True, cwd=ROOT,
                   capture_output=True)


def digest(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def summary():
    return pd.read_csv(ROOT / "results" / "summary.csv").set_index("metric")["value"]


def test_data_is_reproducible():
    run("generate_data.py")
    first = digest(ROOT / "data" / "signals.csv")
    run("generate_data.py")
    assert digest(ROOT / "data" / "signals.csv") == first


def test_new_score_beats_usage_only_score():
    run("run_analysis.py")
    s = summary()
    assert s["new_score_churned_arr_share"] > s["legacy_score_churned_arr_share"]
    assert s["difference_ci_low_points"] > 0


def test_no_telemetry_churns_more_than_opted_in():
    t = pd.read_csv(ROOT / "results" / "telemetry_gap.csv").set_index("telemetry_group")
    assert t.loc["Self-managed, not shared", "churn_rate"] > 1.8 * t.loc["Self-managed, opted in", "churn_rate"]


def test_score_tracks_hidden_health():
    pts = pd.read_csv(ROOT / "results" / "score_points.csv").set_index("flag")["points_subtracted"]
    con = duckdb.connect()
    os.chdir(ROOT)
    for f in sorted((ROOT / "sql").glob("*.sql")):
        con.execute(f.read_text())
    df = con.execute("SELECT * FROM account_view").df()
    df["score"] = 100 - sum(df[f].astype(int) * p for f, p in pts.items())
    m = df.merge(pd.read_csv(ROOT / "data" / "_truth.csv"), on="account_id")
    assert m["score"].corr(m["health"], method="spearman") > 0.4


def test_readme_numbers_match_results():
    s = summary()
    readme = (ROOT / "README.md").read_text()
    quoted = [
        f"{s['new_score_churned_arr_share'] * 100:.0f}% of churned ARR",
        f"up from {s['legacy_score_churned_arr_share'] * 100:.0f}%",
        f"${s['new_score_churned_arr_in_view'] / 1e6:.2f}M",
        f"${s['legacy_score_churned_arr_in_view'] / 1e6:.2f}M",
        f"${s['test_churned_arr'] / 1e6:.2f}M",
        f"{s['difference_points']:.1f} points",
        f"{s['difference_ci_low_points']:.1f} to {s['difference_ci_high_points']:.1f}",
        f"{s['accounts_worked']:.0f} of {s['test_accounts']:.0f}",
        f"${s['annual_value_low_thousands'] / 1e3:.1f}M to ${s['annual_value_high_thousands'] / 1e3:.1f}M",
    ]
    for q in quoted:
        assert q in readme, q


def test_early_warning_reports_both_rates():
    run("retention_metrics.py")
    w = pd.read_csv(ROOT / "results" / "early_warning.csv")
    target = w[(w.score == "health_score") & w.rule.str.startswith("lowest cutoff")].iloc[0]
    assert target.share_of_churned_flagged >= 0.90
    assert target.share_of_flagged_that_churned < 0.25   # catching 90% means mostly false alarms
    c = pd.read_csv(ROOT / "results" / "retention_by_cohort.csv").set_index("cohort")
    assert (c.nrr >= c.grr).all() and c.loc["All 2026 renewals", "accounts"] == 1400


def test_focus_list_beats_both_simple_rules():
    run("focus_list.py")
    comp = pd.read_csv(ROOT / "results" / "focus_list_comparison.csv")
    for _, g in comp.groupby("setting"):
        best = g.set_index("method").revenue_in_play
        assert best["Focus list"] > best["Largest first"] > best["Riskiest first"]
    size = pd.read_csv(ROOT / "results" / "focus_list_test_size.csv").iloc[0]
    assert size.accounts_per_group > 138
