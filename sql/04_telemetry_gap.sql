-- Who shares telemetry, and how often each group churns (all of 2026).
CREATE OR REPLACE TABLE telemetry_gap AS
SELECT
    CASE WHEN deployment = 'SaaS' THEN 'SaaS (always shared)'
         WHEN telemetry_shared THEN 'Self-managed, opted in'
         ELSE 'Self-managed, not shared' END                AS telemetry_group,
    COUNT(*)                                                AS accounts,
    ROUND(SUM(arr) / 1e6, 2)                                AS arr_millions,
    ROUND(AVG(churned::INT), 3)                             AS churn_rate,
    ROUND(SUM(CASE WHEN churned THEN arr ELSE 0 END) / 1e6, 2) AS churned_arr_millions
FROM account_view
GROUP BY 1
ORDER BY churn_rate DESC;
