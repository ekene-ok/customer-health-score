-- One row per account: signals captured 120 days before renewal, turned into yes/no flags,
-- plus the renewal outcome. Renewals from January to June are used to set the score (train);
-- July to December are kept back to test it (test).
CREATE OR REPLACE VIEW account_view AS
SELECT
    a.account_id, a.segment, a.deployment, a.telemetry_shared, a.arr, a.renewal_date,
    CASE WHEN a.renewal_date < DATE '2026-07-01' THEN 'train' ELSE 'test' END AS period,
    s.license_utilization, s.usage_trend_90d, s.sev12_tickets_90d, s.exec_meetings_90d,
    s.champion_left, s.days_payment_late, s.csm_sentiment,
    -- Tier 1 flags: available for every account
    NOT a.telemetry_shared                              AS no_telemetry,
    s.sev12_tickets_90d >= 3                            AS ticket_spike,
    s.exec_meetings_90d = 0                             AS no_exec_meeting,
    s.days_payment_late >= 30                           AS payment_late,
    s.csm_sentiment = 'Red'                             AS sentiment_red,
    s.csm_sentiment = 'Amber'                           AS sentiment_amber,
    -- Tier 2 flags: only where telemetry is shared (false otherwise)
    COALESCE(s.license_utilization < 0.50, FALSE)       AS low_utilization,
    COALESCE(s.usage_trend_90d <= -0.10, FALSE)         AS usage_declining,
    COALESCE(s.license_utilization > 1.00, FALSE)       AS over_usage,
    o.churned, o.expanded
FROM accounts a
JOIN signals s USING (account_id)
JOIN renewal_outcomes o USING (account_id);
