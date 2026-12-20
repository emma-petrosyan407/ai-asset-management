SELECT
    experiment_group,
    COUNT(*) AS interactions,
    COUNT(DISTINCT client_id) AS reached_clients,
    ROUND(AVG(response_minutes), 2)
        AS avg_response_minutes,
    ROUND(100.0 * AVG(recommendation_accepted), 2)
        AS acceptance_rate_pct,
    ROUND(100.0 * AVG(suitability_passed), 2)
        AS suitability_rate_pct,
    ROUND(100.0 * AVG(human_review_required), 2)
        AS human_review_rate_pct
FROM interactions
GROUP BY experiment_group;
