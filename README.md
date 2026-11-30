# Customer Health Score: Does Our Score Warn Us About Churn in Time to Act?

**In one line:** a new customer health score spots far more of the customers who later leave, by using signals every customer has instead of product usage alone.

A health score tells the customer success team which customers are at risk of leaving, so they can step in before renewal. Larkline, a fictional software company, scores customers on product usage only. But many customers run the software on their own servers and don't share usage data, so they all get a neutral score. **Does the score warn the team in time, and can a better one do more?**

## What I found

- **The new score catches 45% of the revenue that later leaves, up from 26%,** when the team focuses on the riskiest 20% of customers
- **Not sharing usage data is itself a warning sign.** Those customers leave at 21%, twice the rate of customers who share it, and the current score can't see them
- **The risk groups mean what they say:** "At risk" customers left at 35%, "Watch" at 16% and "Healthy" at 6%
- **Using more than they pay for signals growth:** those customers expanded 71% of the time

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/01_churned_arr_in_view_dark.png">
  <img alt="The new score puts 45% of churned ARR in front of CS, up from 26%" src="charts/01_churned_arr_in_view.png">
</picture>

**How to read it:** both bars ask the same question: if the team works the riskiest 20% of customers, how much of the revenue that later leaves do they see? The new score sees far more.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/02_telemetry_gap_dark.png">
  <img alt="Self-managed accounts that share no telemetry churn twice as often" src="charts/02_telemetry_gap.png">
</picture>

## Why it matters

The new score puts an extra $3.09M a year of at-risk revenue in front of the team. If they save 20% to 40% of it (an assumption), that's $0.6M to $1.2M a year kept.

## Words used here

- **Churn:** customers who don't renew
- **ARR (annual recurring revenue):** what customers pay per year
- **CS (customer success):** the team that helps customers succeed and renew
- **Telemetry:** usage data the software sends back to the company

<details>
<summary><b>The full analysis: method, detail and how to run it</b> (for technical readers)</summary>

## Tools and data

Built in **DuckDB SQL**, with Python for the data generation, scoring model, bootstrap and charts.

## The question

Larkline's current health score uses product usage only. Most self-managed customers do not share usage data, so the score gives them a neutral 50. **Does that score point CS at the accounts that actually churn, and would a score built for missing data do better?**

## The result

**Replace the usage-only score with a two-tier score: signals every account has (tickets, executive contact, champion changes, CSM sentiment, whether telemetry is shared) plus usage signals where telemetry exists.**

- **The new score puts 45% of churned ARR in front of CS, up from 26%.** Tested on July to December renewals that were held back while the score was set: if CS works the riskiest 20% of accounts (138 of 690), it sees $3.70M of the $8.26M that churned, against $2.16M with the current score. The gain is 18.7 points (95% bootstrap interval 6.2 to 30.9)
- **Not sharing telemetry is a risk signal in itself.** Self-managed accounts that share no usage data churn at 21%, against 10% for those that opt in and 13% for SaaS. They are 38% of accounts but hold 52% of churned ARR ($8.49M of $16.37M). The current score cannot see them, so its riskiest 20% is mostly accounts that do share data
- **The bands separate risk clearly.** On held-back renewals, At risk accounts churned at 35%, Watch at 16% and Healthy at 6%
- **Over-usage is the expansion signal.** Accounts using more than their licence expanded at 71%, against 12% for those within it
- **One signal was dropped.** Late payment adds no warning once the other signals are known, so it scores 0 points and goes to Finance's non-payment process instead

## Charts

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/03_churn_by_band_dark.png">
  <img alt="At-risk accounts churned at 6 times the rate of healthy ones" src="charts/03_churn_by_band.png">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/04_expansion_signal_dark.png">
  <img alt="Accounts using more than their licence expanded 6 times as often" src="charts/04_expansion_signal.png">
</picture>

## The score

Start at 100 and subtract points for each flag that is on. Points are the logistic regression coefficient times 10, fitted on January to June renewals only.

| Signal | Tier | Points |
|---|---|---|
| No telemetry shared | 1 (all accounts) | 10 |
| CSM sentiment red | 1 | 10 |
| 3+ severe tickets in 90 days | 1 | 8 |
| CSM sentiment amber | 1 | 8 |
| Utilization under 50% | 2 (telemetry) | 6 |
| Usage down 10%+ in 90 days | 2 | 6 |
| Champion left | 1 | 5 |
| No exec meeting in 90 days | 1 | 3 |
| Payment 30+ days late | 1 | 0 |

Bands: At risk is 77 or below (the riskiest 20% of the train period), Watch is 78 to 86, Healthy is 87 and above.

Each signal's call to action, owner and deadline are in [docs/signal_playbooks.md](docs/signal_playbooks.md). Every metric's definition and source of truth is in [docs/metric_dictionary.md](docs/metric_dictionary.md).

## What it's worth

Over six months of renewals, the new score puts an extra **$1.54M** of later-churned ARR in front of CS (about $3.09M a year). If CS keeps 20% to 40% of the at-risk ARR it works (an assumption, not a result), that is **$0.6M to $1.2M a year in retained ARR**, from rules any CS platform scorecard can hold.

## Method

1. **Data:** 1,400 accounts renewing across 2026, with signals captured 120 days before each renewal. The data is synthetic, generated with planted effects (see `scripts/generate_data.py`)
2. **Signals:** SQL turns raw fields into yes or no flags (`sql/02_account_view.sql`) and tests each flag's churn rate against the rest (`sql/03_signal_validation.sql`)
3. **Score:** a logistic regression on January to June renewals sets the points; the score is then frozen
4. **Test:** July to December renewals are scored with the frozen points and bands. Both scores are judged on the share of churned ARR in their riskiest 20% of accounts, with a 2,000-sample bootstrap for the interval
5. **Check:** a hidden file of each account's true health (used only by the tests) confirms the score tracks real health

## How to run

```
pip install -r requirements.txt
python scripts/generate_data.py
python scripts/run_analysis.py
python scripts/make_charts.py
pytest tests
```

## What is in the repo

| Path | Contents |
|---|---|
| `scripts/generate_data.py` | Synthetic accounts, signals and renewal outcomes (fixed seed) |
| `sql/` | Load, flag, signal validation, telemetry gap, expansion signal and the current usage-only score |
| `scripts/run_analysis.py` | Fits the points, sets bands, runs the held-back test and bootstrap |
| `scripts/make_charts.py` | The four charts |
| `results/` | Every table the README quotes |
| `docs/` | Metric dictionary and signal playbooks |
| `tests/` | Reproducibility and result checks |

All companies, accounts and figures are fictional. The data is synthetic.

</details>
