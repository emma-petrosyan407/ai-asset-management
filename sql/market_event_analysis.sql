SELECT
    e.event_type,
    e.severity,
    i.experiment_group,
    COUNT(*) AS interactions,
    ROUND(AVG(i.response_minutes), 2)
        AS avg_response_minutes,
    ROUND(
        100.0 * AVG(i.recommendation_accepted), 2
    ) AS acceptance_rate_pct,
    ROUND(
        100.0 * AVG(i.suitability_passed), 2
    ) AS suitability_rate_pct
FROM interactions i
JOIN market_events e
    ON i.event_id = e.event_id
GROUP BY
    e.event_type,
    e.severity,
    i.experiment_group
ORDER BY
    e.event_type,
    e.severity,
    i.experiment_group;
