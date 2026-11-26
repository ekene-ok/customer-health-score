-- Does using more than the licence allows predict expansion? Accounts that share telemetry, all of 2026.
CREATE OR REPLACE TABLE expansion_signal AS
SELECT
    CASE WHEN over_usage THEN 'Over licensed entitlement' ELSE 'Within entitlement' END AS usage_group,
    COUNT(*)                                  AS accounts,
    ROUND(AVG(expanded::INT), 3)              AS expansion_rate
FROM account_view
WHERE telemetry_shared
GROUP BY 1
ORDER BY expansion_rate DESC;
