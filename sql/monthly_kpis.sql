WITH monthly AS (
    SELECT
        month,
        SUM(opening_aum_rub) AS opening_aum,
        SUM(closing_aum_rub) AS closing_aum,
        SUM(investment_pnl_rub) AS investment_pnl,
        SUM(net_flow_rub) AS net_flow,
        SUM(fee_revenue_rub) AS fee_revenue,
        SUM(active_start) AS active_start,
        SUM(active_end) AS active_clients,
        SUM(churned) AS churned_clients
    FROM client_monthly
    GROUP BY month
)
SELECT *,
    ROUND(
        100.0 * churned_clients
        / NULLIF(active_start, 0), 4
    ) AS churn_rate_pct,
    ROUND(
        100.0 * net_flow
        / NULLIF(opening_aum, 0), 4
    ) AS net_flow_rate_pct,
    ROUND(
        closing_aum
        / NULLIF(active_clients, 0), 2
    ) AS aum_per_client,
    ROUND(
        100.0 * (closing_aum - opening_aum)
        / NULLIF(opening_aum, 0), 4
    ) AS aum_growth_pct,
    SUM(fee_revenue) OVER (
        ORDER BY month
    ) AS cumulative_fee_revenue
FROM monthly
ORDER BY month;
