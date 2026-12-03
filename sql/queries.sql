-- Compute symmetric prediction flips by clinical cohort
SELECT
    cohort_group,
    COUNT(*) AS patients,
    SUM(CASE WHEN baseline_pred <> candidate_pred THEN 1 ELSE 0 END) AS flipped_patients,
    ROUND(100.0 * SUM(CASE WHEN baseline_pred <> candidate_pred THEN 1 ELSE 0 END) / COUNT(*), 2) AS flip_rate_pct
FROM readmission_prediction_audit
GROUP BY cohort_group
ORDER BY flip_rate_pct DESC;
