# Customer metric dictionary

One definition per metric, one source of truth for each, so dashboards, the CS platform and any CS agent read the same numbers. If a metric is not in this file, nothing should score on it.

| Metric | Definition | Source of truth | Refresh | Owner | Used by |
|---|---|---|---|---|---|
| ARR | Annual recurring subscription value on the current contract, in USD | Billing system (contract line items) | Daily | Finance | Dashboards, renewal forecast, CS agent |
| Renewal date | End date of the current subscription term | CRM opportunity (renewal) | Daily | Sales Ops | Snapshot timing, renewal CTAs |
| Snapshot date | Renewal date minus 120 days; every health signal is read as of this date | Derived | Daily | CS Ops | Health score |
| Deployment | SaaS or self-managed, per the active licence | Licence management tool | Daily | CS Ops | Telemetry tier, licensing rules |
| Telemetry shared | Yes if usage data was received in the last 30 days (SaaS always yes) | Product telemetry pipeline | Daily | Product | Score tier, opt-in CTA |
| Licence utilization | Active production usage divided by licensed entitlement, last 30 days | Product telemetry pipeline | Daily | Product | Tier 2 score, expansion CTA |
| Usage trend (90 days) | Percent change in active usage, last 30 days versus the 30 days ending 90 days ago | Product telemetry pipeline | Weekly | Product | Tier 2 score |
| Severe tickets (90 days) | Count of severity 1 and 2 support tickets opened in the last 90 days | Support desk | Daily | Support | Tier 1 score, escalation CTA |
| Exec meetings (90 days) | Logged meetings with a customer director level or above in the last 90 days | CRM activity | Daily | CS | Tier 1 score |
| Champion left | Primary champion marked as departed in the last 180 days | CRM contact record | Daily | CS | Tier 1 score, sponsor CTA |
| Days payment late | Days past due on the oldest open invoice | Billing system | Daily | Finance | Non-payment process (not scored) |
| CSM sentiment | Red, Amber or Green, set by the account CSM and reviewed monthly | CS platform | Monthly | CS | Tier 1 score |
| Health score | 100 minus the points for each flag that is on (see score_points.csv) | CS platform scorecard | Daily | CS Ops | CTAs, dashboards, CS agent |
| Health band | At risk (77 or below), Watch (78 to 86), Healthy (87 and above) | CS platform scorecard | Daily | CS Ops | CTAs, capacity planning |
| Churned | Subscription not renewed by 30 days after the renewal date | Billing system | Monthly | Finance | Score validation |
| Expanded | Renewed at 10% or more above prior ARR | Billing system | Monthly | Finance | Expansion signal validation |
| GRR (gross revenue retention) | ARR renewed from a cohort, excluding expansion, divided by the cohort's starting ARR | Billing system | Monthly | Finance | Retention reporting, QBRs |
| NRR (net revenue retention) | ARR renewed from a cohort including expansion, divided by the cohort's starting ARR | Billing system | Monthly | Finance | Retention reporting, QBRs |
| Early-warning catch rate | Share of churned accounts that were flagged At risk at the snapshot (120 days before renewal) | CS platform scorecard plus billing | Quarterly | CS Ops | Score review |
| Early-warning hit rate | Share of accounts flagged At risk that went on to churn; always reported next to the catch rate | CS platform scorecard plus billing | Quarterly | CS Ops | Score review, CS capacity |

## Rules
- A metric changes definition only through CS Ops, with the change logged here and dated
- Dashboards and agents read the CS platform fields, never their own copies of the raw data
- Missing data is stored as missing, never as a neutral default (the old score's main flaw)
