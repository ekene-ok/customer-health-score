-- Does each signal predict churn? Churn rate when the flag is on versus off, train period only.
CREATE OR REPLACE TABLE signal_validation AS
WITH long AS (
    SELECT 'No telemetry shared' AS signal, no_telemetry AS flag, churned FROM account_view WHERE period = 'train'
    UNION ALL SELECT 'Champion left', champion_left, churned FROM account_view WHERE period = 'train'
    UNION ALL SELECT '3+ severe tickets in 90 days', ticket_spike, churned FROM account_view WHERE period = 'train'
    UNION ALL SELECT 'No exec meeting in 90 days', no_exec_meeting, churned FROM account_view WHERE period = 'train'
    UNION ALL SELECT 'Payment 30+ days late', payment_late, churned FROM account_view WHERE period = 'train'
    UNION ALL SELECT 'CSM sentiment red', sentiment_red, churned FROM account_view WHERE period = 'train'
    UNION ALL SELECT 'Utilization under 50%', low_utilization, churned FROM account_view WHERE period = 'train'
    UNION ALL SELECT 'Usage down 10%+ in 90 days', usage_declining, churned FROM account_view WHERE period = 'train'
)
SELECT
    signal,
    SUM(CASE WHEN flag THEN 1 ELSE 0 END)                                   AS accounts_flagged,
    ROUND(AVG(CASE WHEN flag THEN churned::INT END), 3)                     AS churn_rate_flagged,
    ROUND(AVG(CASE WHEN NOT flag THEN churned::INT END), 3)                 AS churn_rate_not_flagged,
    ROUND(AVG(CASE WHEN flag THEN churned::INT END)
          / AVG(CASE WHEN NOT flag THEN churned::INT END), 2)               AS churn_ratio
FROM long
GROUP BY signal
ORDER BY churn_ratio DESC;
