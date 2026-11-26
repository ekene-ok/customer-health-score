-- The score in use today: usage only, 0 to 100. Accounts with no telemetry get a neutral 50,
-- so the score cannot tell a healthy silent account from a failing one.
CREATE OR REPLACE VIEW legacy_score AS
SELECT
    account_id,
    CASE WHEN telemetry_shared THEN
        ROUND(70 * LEAST(license_utilization, 1.0)
              + 30 * (LEAST(GREATEST(usage_trend_90d, -0.30), 0.30) + 0.30) / 0.60, 1)
    ELSE 50 END AS legacy_score
FROM account_view;
