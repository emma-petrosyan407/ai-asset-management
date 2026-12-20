-- One row per reached client; equal client weighting, not interaction weighting.
SELECT c.client_id, c.experiment_group,
       COUNT(*) AS interactions,
       AVG(i.response_minutes) AS response_minutes,
       AVG(i.recommendation_accepted) AS acceptance,
       AVG(i.suitability_passed) AS suitability,
       AVG(i.human_review_required) AS human_review
FROM clients c JOIN interactions i ON c.client_id = i.client_id
GROUP BY c.client_id, c.experiment_group;
