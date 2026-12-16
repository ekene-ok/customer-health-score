# Customer Health Score: Does Our Score Warn Us About Churn in Time to Act?

**In one line:** a new customer health score spots far more of the customers who later leave, by using signals every customer has instead of product usage alone.

A health score tells the customer success team which customers are at risk of leaving, so they can step in before renewal. Larkline, a fictional software company, scores customers on product usage only. But many customers run the software on their own servers and don't share usage data, so they all get a neutral score. **Does the score warn the team in time, and can a better one do more?**

## What I found

- **The new score catches 45% of the revenue that later leaves, up from 26%,** when the team focuses on the riskiest 20% of customers
- **Not sharing usage data is itself a warning sign.** Those customers leave at 21%, twice the rate of customers who share it, and the current score can't see them
- **The risk groups mean what they say:** "At risk" customers left at 35%, "Watch" at 16% and "Healthy" at 6%
- **Using more than they pay for signals growth:** those customers expanded 71% of the time
- **A 90% early-warning target needs a partner measure.** The score flags accounts 120 days before renewal. Its "At risk" group is 19% of accounts and holds 48% of those that later left. To flag 90% of them, it would have to flag 77% of all accounts, and only 17% of those would actually leave
- **Who the team calls matters as much as the score.** If the team can work one account in five, a list that weighs each account's risk of leaving and its room to grow puts about $1.65M of revenue in play. That's 14% more than calling the biggest accounts and 45% more than calling only the riskiest, which misses almost every account that would grow

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/01_churned_arr_in_view_dark.png">
  <img alt="The new score puts 45% of churned ARR in front of CS, up from 26%" src="charts/01_churned_arr_in_view.png">
</picture>

**How to read it:** both bars ask the same question: if the team works the riskiest 20% of customers, how much of the revenue that later leaves do they see? The new score sees far more.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/02_telemetry_gap_dark.png">
  <img alt="Self-managed accounts that share no telemetry churn twice as often" src="charts/02_telemetry_gap.png">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/05_early_warning_tradeoff_dark.png">
  <img alt="Flagging 90% of churned accounts early would mean flagging 77% of all accounts" src="charts/05_early_warning_tradeoff.png">
</picture>

**How to read it:** the grey bars show how many of all accounts get flagged, and the coloured bars how many of the accounts that later left were among them. A target on the coloured bar alone can be hit by flagging almost everyone.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/06_focus_list_dark.png">
  <img alt="A focus list that weighs risk and room to grow puts $1.65M in play, more than calling the largest or riskiest accounts" src="charts/06_focus_list.png">
</picture>

**How to read it:** each bar is one way to pick the same 138 accounts. The longer the bar, the more revenue a call could save or grow. The grey lines under each name count how many accounts on that list later left and how many grew.

## Why it matters

The new score puts an extra $3.09M a year of at-risk revenue in front of the team. If they save 20% to 40% of it (an assumption), that's $0.6M to $1.2M a year kept.

Proving that calls work takes longer than most teams expect. A fair test, with similar accounts left uncalled, needs about 575 accounts in each group, more than four times the team's list. So the team should judge calls on early signs first, such as meetings held and add-ons started, and test its automated outreach on the larger group of accounts nobody calls.

## Words used here

- **Churn:** customers who don't renew
- **ARR (annual recurring revenue):** what customers pay per year
- **CS (customer success):** the team that helps customers succeed and renew
- **Telemetry:** usage data the software sends back to the company
- **Expansion:** customers who buy more when they renew
- **GRR and NRR (gross and net revenue retention):** the share of last year's ARR kept, before and after customers expanded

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

## Retention reporting

GRR and NRR for every 2026 renewal, from `scripts/retention_metrics.py`. GRR counts only ARR lost to churn, because the data has no downgrades. The data records whether an account expanded, not by how much, so each expansion is sized at 15% to 40% of its ARR (seeded). That makes NRR an estimate; GRR comes straight from the data.

| Cohort | Accounts | Starting ARR | Churned ARR | Expansion ARR (estimated) | GRR | NRR |
|---|---|---|---|---|---|---|
| All 2026 renewals | 1,400 | $120.6M | $16.36M | $4.98M | 86.4% | 90.6% |
| Q1 2026 | 348 | $28.7M | $4.06M | $1.27M | 85.8% | 90.2% |
| Q2 2026 | 362 | $29.6M | $4.04M | $1.03M | 86.3% | 89.8% |
| Q3 2026 | 341 | $30.9M | $4.89M | $1.44M | 84.2% | 88.8% |
| Q4 2026 | 349 | $31.5M | $3.37M | $1.25M | 89.3% | 93.3% |
| Enterprise | 489 | $80.4M | $9.09M | $3.30M | 88.7% | 92.8% |
| Mid-market | 911 | $40.2M | $7.28M | $1.69M | 81.9% | 86.1% |

Mid-market keeps less than Enterprise on both measures (81.9% against 88.7% GRR), which is where the score's riskiest accounts sit. At 86.4% GRR and 90.6% NRR overall, this fictional company sits well below common SaaS targets such as 95% and 110%.

## Early-warning check

Every signal is read 120 days before renewal, so every flag comes at least 90 days early. On the held-back July to December renewals:

| Score | Rule | Accounts flagged | Churned accounts caught | Flagged accounts that churned |
|---|---|---|---|---|
| New score | at-risk band (riskiest 20% in training) | 19% | 48% | 35% |
| New score | lowest cutoff that flags 90% of churned accounts | 77% | 91% | 17% |
| Current usage-only score | at-risk band (riskiest 20% in training) | 52% | 75% | 20% |
| Current usage-only score | lowest cutoff that flags 90% of churned accounts | 74% | 91% | 18% |

A target such as "90% of churned accounts flagged 90 days ahead" is easy to hit by flagging nearly everyone, and the CS team would soon ignore the flags. It needs a partner measure: the share of flagged accounts that actually leave, and a cap on how many accounts CS can work. For this book, the honest pairing is the At risk band (catches about half of churned accounts, a third of flagged accounts leave) plus the Watch band for lighter-touch follow-up. The current usage-only score's "at risk" group is large because it rates every account without usage data as neutral, so many accounts tie at the cutoff.

## Who the team should call

From `scripts/focus_list.py`. The team can work 20% of the July to December renewals (138 of 690 accounts). Three ways to pick them:

- **Largest first:** the biggest ARR
- **Riskiest first:** the lowest health score
- **Focus list:** each account's expected value of a call, ARR x (chance of churn x save rate + chance of expanding x expansion size x lift from a call). Chances come from January to June renewals: churn by health band, expansion by band and whether the account is over its licence. Expansion size is 27.5% of ARR, the middle of the 15% to 40% used for NRR

Each list is scored on what actually happened: churned ARR on the list times the save rate, plus expanded ARR times expansion size times the lift from a call. The save rate and the lift are not in the data, so they run at three settings:

| Setting | Save rate | Lift from a call | Focus list | Largest first | Riskiest first | Focus list vs largest | Focus list vs riskiest |
|---|---|---|---|---|---|---|---|
| Low | 20% | 10% | $1.05M | $0.91M | $0.75M | +15% | +39% |
| Middle | 30% | 20% | $1.65M | $1.44M | $1.13M | +14% | +45% |
| High | 40% | 30% | $2.26M | $1.98M | $1.51M | +14% | +49% |

The order holds at every setting. Largest first catches only 17 of the accounts that later left; riskiest first catches 48 of them but only 4 that grew. The focus list's 138 accounts split into 125 to save and 13 to grow (`results/focus_list.csv`); every other account goes to automated in-app and email programs.

**How long a fair test takes.** On the focus list, 21% of accounts churned. Showing that calls cut that to 14.7% (the middle save rate) with a two-sided 5% test and 80% power needs 575 accounts in each group (`results/focus_list_test_size.csv`), more than four times the list. Read calls on leading signs (meetings held, add-ons started, renewal intent) and pool results across halves; run the randomised test on the automated programs, where the groups are large enough.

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
python scripts/retention_metrics.py
python scripts/focus_list.py
python scripts/make_charts.py
pytest tests
```

## What is in the repo

| Path | Contents |
|---|---|
| `scripts/generate_data.py` | Synthetic accounts, signals and renewal outcomes (fixed seed) |
| `sql/` | Load, flag, signal validation, telemetry gap, expansion signal and the current usage-only score |
| `scripts/run_analysis.py` | Fits the points, sets bands, runs the held-back test and bootstrap |
| `scripts/retention_metrics.py` | GRR and NRR by cohort, and the early-warning check |
| `scripts/focus_list.py` | Who the team should call: the focus list, its comparison and the test size |
| `scripts/make_charts.py` | The six charts |
| `results/` | Every table the README quotes |
| `docs/` | Metric dictionary and signal playbooks |
| `tests/` | Reproducibility and result checks |

All companies, accounts and figures are fictional. The data is synthetic.

</details>
