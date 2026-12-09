"""Retention metrics and an early-warning check, the way a renewals team would report them.

1. Gross and net revenue retention (GRR and NRR) by renewal quarter and segment, for all 2026 renewals.
   GRR = ARR kept from renewing customers, before any expansion. NRR adds expansion.
   The data records whether an account expanded, not by how much, so each expansion is sized at 15% to 40%
   of its ARR (seeded, an assumption stated in the README). Downgrades are not in the data, so GRR here
   counts churn only.

2. Early warning: the score is captured 120 days before renewal, so every flag is at least 90 days early.
   On the held-back July to December renewals, for the new score and the legacy usage-only score:
   - share of churned accounts flagged at risk (catch rate)
   - share of flagged accounts that actually churned (hit rate)
   - share of all accounts flagged (workload for the CS team)
   Then the cutoff each score would need to flag 90% of churned accounts, and what that costs in workload.
   A catch-rate target on its own is easy to game by flagging everyone, so it needs the hit rate beside it.

Writes results/retention_by_cohort.csv and results/early_warning.csv. Run after scripts/run_analysis.py.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
SEED, EXPANSION = 7, (0.15, 0.40)
TARGET_CATCH = 0.90


def retention(df):
    start = df.arr.sum()
    lost = df.loc[df.churned, "arr"].sum()
    grown = df.loc[df.expanded, "expansion_arr"].sum()
    return pd.Series({"accounts": len(df), "starting_arr": round(start), "churned_arr": round(lost),
                      "expansion_arr": round(grown), "grr": round((start - lost) / start, 3),
                      "nrr": round((start - lost + grown) / start, 3)})


def flag_stats(test, col, cutoff):
    flagged = test[col] <= cutoff
    churned = test.churned
    return {"score": col, "cutoff": float(cutoff),
            "share_of_accounts_flagged": round(flagged.mean(), 3),
            "share_of_churned_flagged": round((flagged & churned).sum() / churned.sum(), 3),
            "share_of_flagged_that_churned": round((flagged & churned).sum() / max(flagged.sum(), 1), 3),
            "accounts_flagged": int(flagged.sum())}


def main():
    rng = np.random.default_rng(SEED)
    df = pd.read_csv(RES / "account_scores.csv", parse_dates=["renewal_date"])
    df["expansion_arr"] = np.where(df.expanded, df.arr * rng.uniform(*EXPANSION, len(df)), 0.0)
    df["quarter"] = "Q" + df.renewal_date.dt.quarter.astype(str) + " 2026"

    rows = [retention(df).rename("All 2026 renewals")]
    rows += [retention(g).rename(q) for q, g in df.groupby("quarter")]
    rows += [retention(g).rename(s) for s, g in df.groupby("segment")]
    coh = pd.DataFrame(rows).rename_axis("cohort").reset_index()
    coh.to_csv(RES / "retention_by_cohort.csv", index=False)

    test = df[df.period == "test"]
    train = df[df.period == "train"]
    out = []
    for col in ("health_score", "legacy_score"):
        band_cut = np.quantile(train[col], 0.20)           # the at-risk band, set on Jan to Jun renewals
        out.append(dict(flag_stats(test, col, band_cut), rule="at-risk band (riskiest 20% in training)"))
        for cut in sorted(test[col].unique()):              # lowest cutoff that catches 90% of churned accounts
            st = flag_stats(test, col, cut)
            if st["share_of_churned_flagged"] >= TARGET_CATCH:
                out.append(dict(st, rule="lowest cutoff that flags 90% of churned accounts"))
                break
    ew = pd.DataFrame(out)
    ew.to_csv(RES / "early_warning.csv", index=False)
    print(coh.to_string(index=False))
    print(ew.to_string(index=False))


if __name__ == "__main__":
    main()
