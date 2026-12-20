SELECT
    c.experiment_group,
    COUNT(DISTINCT c.client_id) AS clients,
    SUM(m.churned) AS churned_clients,
    ROUND(
        100.0 * SUM(m.churned)
        / COUNT(DISTINCT c.client_id), 4
    ) AS annual_churn_pct,
    SUM(m.net_flow_rub) AS net_flow,
    SUM(m.fee_revenue_rub) AS fee_revenue,
    SUM(CASE WHEN m.month = '2025-01-01'
        THEN m.opening_aum_rub ELSE 0 END
    ) AS initial_aum,
    SUM(CASE WHEN m.month = '2025-12-01'
        THEN m.closing_aum_rub ELSE 0 END
    ) AS final_aum
FROM clients c
JOIN client_monthly m
    ON c.client_id = m.client_id
GROUP BY c.experiment_group;
