"""Run the SQL, set the new health score on January to June renewals, and test it on July to December.

The new score is a points score a CS platform can hold: start at 100 and subtract points for each
flag that is on. Points come from a logistic regression on the train period (coefficient x 10, rounded),
so every point value is explainable. Both scores are judged on the same question: if CS works the
riskiest 20% of accounts, how much of the ARR that later churned would they have been looking at?
"""
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FLAGS = ["no_telemetry", "champion_left", "ticket_spike", "no_exec_meeting", "payment_late",
         "sentiment_red", "sentiment_amber", "low_utilization", "usage_declining"]
LABELS = {
    "no_telemetry": "No telemetry shared", "champion_left": "Champion left",
    "ticket_spike": "3+ severe tickets in 90 days", "no_exec_meeting": "No exec meeting in 90 days",
    "payment_late": "Payment 30+ days late", "sentiment_red": "CSM sentiment red",
    "sentiment_amber": "CSM sentiment amber", "low_utilization": "Utilization under 50%",
    "usage_declining": "Usage down 10%+ in 90 days",
}
WORK_SHARE = 0.20          # CS works the riskiest 20% of accounts
SAVE_RATE = (0.20, 0.40)   # assumption: share of worked at-risk ARR that CS keeps
BOOT = 2000
SEED = 7


def run_sql(con):
    for f in sorted((ROOT / "sql").glob("*.sql")):
        con.execute(f.read_text())


def capture(df, score_col):
    """Share of churned ARR in the riskiest WORK_SHARE of accounts (lowest score first, ties by id)."""
    d = df.sort_values([score_col, "account_id"])
    k = int(round(len(d) * WORK_SHARE))
    worked = d.head(k)
    total = d.loc[d.churned, "arr"].sum()
    return worked.loc[worked.churned, "arr"].sum() / total, worked.loc[worked.churned, "arr"].sum()


def main():
    RES.mkdir(exist_ok=True)
    con = duckdb.connect()
    import os
    os.chdir(ROOT)
    run_sql(con)

    for t in ["signal_validation", "telemetry_gap", "expansion_signal"]:
        con.execute(f"SELECT * FROM {t}").df().to_csv(RES / f"{t}.csv", index=False)

    df = con.execute("SELECT v.*, l.legacy_score FROM account_view v JOIN legacy_score l USING (account_id) ORDER BY account_id").df()
    for f in FLAGS + ["churned", "expanded"]:
        df[f] = df[f].astype(bool)

    train, test = df[df.period == "train"].copy(), df[df.period == "test"].copy()

    # Fit on train and turn coefficients into points
    model = LogisticRegression(C=1e6, max_iter=1000)
    model.fit(train[FLAGS].astype(int), train.churned.astype(int))
    points = {f: int(max(0, round(c * 10))) for f, c in zip(FLAGS, model.coef_[0])}
    pts = pd.DataFrame({"flag": FLAGS, "signal": [LABELS[f] for f in FLAGS],
                        "coefficient": model.coef_[0].round(3),
                        "points_subtracted": [points[f] for f in FLAGS],
                        "tier": ["Tier 2 (telemetry)" if f in ("low_utilization", "usage_declining")
                                 else "Tier 1 (all accounts)" for f in FLAGS]})
    pts.sort_values("points_subtracted", ascending=False).to_csv(RES / "score_points.csv", index=False)

    def score(d):
        return (100 - sum(d[f].astype(int) * p for f, p in points.items())).clip(0, 100)

    df["health_score"] = score(df)
    train, test = df[df.period == "train"].copy(), df[df.period == "test"].copy()

    # Bands from the train distribution, applied unchanged to test
    at_risk_cut = np.quantile(train.health_score, 0.20)
    watch_cut = np.quantile(train.health_score, 0.50)

    def band(s):
        return np.where(s <= at_risk_cut, "At risk", np.where(s <= watch_cut, "Watch", "Healthy"))

    test["band"] = band(test.health_score)
    # Account-level scores, for the retention and early-warning checks in scripts/retention_metrics.py
    keep = ["account_id", "segment", "arr", "renewal_date", "period", "telemetry_shared", "churned", "expanded",
            "health_score", "legacy_score"]
    df[keep].assign(band=band(df.health_score)).to_csv(RES / "account_scores.csv", index=False)
    bands = (test.groupby("band")
             .agg(accounts=("account_id", "size"), churn_rate=("churned", "mean"),
                  churned_arr=("arr", lambda s: s[test.loc[s.index, "churned"]].sum()))
             .reindex(["At risk", "Watch", "Healthy"]).reset_index())
    bands["churn_rate"] = bands.churn_rate.round(3)
    bands.to_csv(RES / "test_bands.csv", index=False)

    # Head-to-head on the held-back half
    new_share, new_arr = capture(test, "health_score")
    old_share, old_arr = capture(test, "legacy_score")
    churned_total = test.loc[test.churned, "arr"].sum()
    rng = np.random.default_rng(SEED)
    diffs = []
    for _ in range(BOOT):
        b = test.sample(len(test), replace=True, random_state=int(rng.integers(1e9)))
        b = b.assign(account_id=b.account_id + "_" + pd.Series(range(len(b)), index=b.index).astype(str))
        diffs.append(capture(b, "health_score")[0] - capture(b, "legacy_score")[0])
    lo, hi = np.quantile(diffs, [0.025, 0.975])

    # Where the legacy score's riskiest 20% sits: share with no telemetry
    k = int(round(len(test) * WORK_SHARE))
    legacy_worked = test.sort_values(["legacy_score", "account_id"]).head(k)
    new_worked = test.sort_values(["health_score", "account_id"]).head(k)

    # Value: extra churned ARR in view per half year, annualised, times an assumed save rate
    extra_half_year = new_arr - old_arr
    value = [round(extra_half_year * 2 * r / 1e3) for r in SAVE_RATE]

    summary = pd.DataFrame([
        ("test_accounts", len(test)),
        ("test_churned_accounts", int(test.churned.sum())),
        ("test_churned_arr", round(churned_total)),
        ("accounts_worked", k),
        ("new_score_churned_arr_share", round(new_share, 3)),
        ("legacy_score_churned_arr_share", round(old_share, 3)),
        ("difference_points", round((new_share - old_share) * 100, 1)),
        ("difference_ci_low_points", round(lo * 100, 1)),
        ("difference_ci_high_points", round(hi * 100, 1)),
        ("new_score_churned_arr_in_view", round(new_arr)),
        ("legacy_score_churned_arr_in_view", round(old_arr)),
        ("legacy_worked_no_telemetry_share", round((~legacy_worked.telemetry_shared).mean(), 3)),
        ("new_worked_no_telemetry_share", round((~new_worked.telemetry_shared).mean(), 3)),
        ("all_accounts_no_telemetry_share", round((~df.telemetry_shared).mean(), 3)),
        ("at_risk_cutoff_score", float(at_risk_cut)),
        ("watch_cutoff_score", float(watch_cut)),
        ("annual_value_low_thousands", value[0]),
        ("annual_value_high_thousands", value[1]),
    ], columns=["metric", "value"])
    summary.to_csv(RES / "summary.csv", index=False)
    print(summary.to_string(index=False))
    print(pts.to_string(index=False))
    print(bands.to_string(index=False))


if __name__ == "__main__":
    main()
