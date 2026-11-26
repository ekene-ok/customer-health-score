# Signals, calls to action and playbooks

Each signal triggers one call to action (CTA) in the CS platform, with an owner and a deadline. Points are subtracted from a starting score of 100; values come from `results/score_points.csv`.

| Signal | Points | CTA | Playbook | Owner | Due |
|---|---|---|---|---|---|
| Health band: At risk (77 or below) | n/a | Renewal risk review | Review all open signals, agree a save plan, confirm the commercial position with the AE | CSM and CS manager | 5 business days |
| No telemetry shared | 10 | Telemetry opt-in offer | Offer the value exchange: early warning before an overage and a usage benchmark report, in return for sharing usage data | CSM | Next scheduled touchpoint |
| CSM sentiment red | 10 | Escalation review | CS manager joins the next call; agree what has to change and by when | CS manager | 10 business days |
| 3+ severe tickets in 90 days | 8 | Support escalation | Joint review with the Support lead of root causes and open tickets; share a fix plan with the customer | Support lead and CSM | 2 business days |
| CSM sentiment amber | 8 | Check-in | Structured check-in on goals and blockers; update the success plan | CSM | 15 business days |
| Utilization under 50% | 6 | Adoption plan | Map unused entitlement to use cases; offer enablement sessions | CSM | 15 business days |
| Usage down 10%+ in 90 days | 6 | Usage drop review | Find out why usage fell (project ended, team change, migration) before the customer raises it | CSM | 10 business days |
| Champion left | 5 | Re-establish sponsor | Identify and meet the new owner; re-run the value story | CSM and AE | 10 business days |
| No exec meeting in 90 days | 3 | Executive touchpoint | Book an executive business review | CSM | 30 business days |
| Payment 30+ days late | 0 | Finance non-payment process | Adds no warning beyond the other signals, so it is handled by the Finance process and kept out of the score | Finance | Per policy |
| Over licensed entitlement | n/a (expansion) | Expansion conversation | Share usage against entitlement; propose a right-sized licence before the true-up | AE and CSM | Before the next renewal quote |

## Review cadence
- Quarterly: rerun `scripts/run_analysis.py` on the latest renewals and check each signal still predicts churn
- Retire any signal whose churn ratio falls below 1.2 for two quarters in a row
