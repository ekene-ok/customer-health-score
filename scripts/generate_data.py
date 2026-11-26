"""Generate synthetic customer data for Larkline, a fictional enterprise workflow software vendor.

Larkline sells annual subscriptions, either as SaaS or as self-managed software that customers run on
their own servers. SaaS customers always send usage telemetry; self-managed customers send it only if
they opt in. Every account renews during 2026, and all signals are captured 120 days before renewal.

Planted effects the analysis has to find from the data alone:
  1. Self-managed customers who do not share telemetry are less engaged, and churn more often
  2. A champion leaving raises churn risk on top of general health
  3. Usage above the licensed entitlement (over-usage) predicts expansion
  4. The legacy usage-only score treats missing telemetry as "neutral", so it cannot see most of the risk

A hidden file (data/_truth.csv) holds each account's underlying health. Only the tests read it.
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 20261126
N = 1400
OUT = Path(__file__).resolve().parents[1] / "data"


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def main():
    rng = np.random.default_rng(SEED)
    OUT.mkdir(exist_ok=True)

    ids = [f"ACC-{i:05d}" for i in range(1, N + 1)]
    health = rng.normal(0, 1, N)                          # hidden underlying health

    segment = np.where(rng.random(N) < 0.35, "Enterprise", "Mid-market")
    deployment = np.where(rng.random(N) < 0.45, "SaaS", "Self-managed")
    opt_in = rng.random(N) < sigmoid(-0.75 + 0.6 * health)   # engaged customers opt in more
    telemetry = (deployment == "SaaS") | opt_in

    arr = np.where(segment == "Enterprise",
                   rng.lognormal(np.log(150_000), 0.5, N),
                   rng.lognormal(np.log(40_000), 0.5, N)).round(-2)

    start = np.datetime64("2026-01-01")
    renewal = start + rng.integers(0, 365, N).astype("timedelta64[D]")
    snapshot = renewal - np.timedelta64(120, "D")

    # Signals: all accounts
    tickets = rng.poisson(np.exp(0.55 - 0.5 * health))
    exec_meetings = rng.poisson(np.exp(0.3 + 0.45 * health))
    champion_left = rng.random(N) < sigmoid(-2.2 - 0.5 * health)
    late = rng.random(N) < sigmoid(-2.1 - 0.7 * health)
    days_late = np.where(late, rng.integers(15, 91, N), 0)
    mood = health + rng.normal(0, 1.4, N)                 # CSM read on the account: noisy
    sentiment = np.where(mood > 0.35, "Green", np.where(mood < -0.95, "Red", "Amber"))

    # Signals: telemetry only
    util_true = np.clip(0.68 + 0.17 * health + rng.normal(0, 0.16, N), 0.05, 1.6)
    trend_true = 0.07 * health + rng.normal(0, 0.12, N)
    utilization = np.where(telemetry, util_true.round(3), np.nan)
    usage_trend = np.where(telemetry, trend_true.round(3), np.nan)

    # Outcomes at renewal
    churn_logit = (-2.75 - 1.25 * health + 0.35 * (~telemetry) + 0.9 * champion_left
                   + 0.3 * (segment == "Mid-market"))
    churned = rng.random(N) < sigmoid(churn_logit)
    expand_logit = -2.0 + 0.5 * health + 2.0 * (util_true > 1.0)
    expanded = (~churned) & (rng.random(N) < sigmoid(expand_logit))

    accounts = pd.DataFrame({
        "account_id": ids, "segment": segment, "deployment": deployment,
        "telemetry_shared": telemetry, "arr": arr,
        "renewal_date": renewal, "snapshot_date": snapshot,
    })
    signals = pd.DataFrame({
        "account_id": ids, "snapshot_date": snapshot,
        "license_utilization": utilization, "usage_trend_90d": usage_trend,
        "sev12_tickets_90d": tickets, "exec_meetings_90d": exec_meetings,
        "champion_left": champion_left, "days_payment_late": days_late,
        "csm_sentiment": sentiment,
    })
    outcomes = pd.DataFrame({
        "account_id": ids, "renewal_date": renewal,
        "churned": churned, "expanded": expanded,
    })
    truth = pd.DataFrame({"account_id": ids, "health": health.round(4),
                          "true_utilization": util_true.round(3)})

    accounts.to_csv(OUT / "accounts.csv", index=False)
    signals.to_csv(OUT / "signals.csv", index=False)
    outcomes.to_csv(OUT / "renewal_outcomes.csv", index=False)
    truth.to_csv(OUT / "_truth.csv", index=False)
    print(f"Wrote {N} accounts to {OUT}")


if __name__ == "__main__":
    main()
