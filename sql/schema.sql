-- Paired model prediction audit table for readmission risk releases
CREATE TABLE IF NOT EXISTS readmission_prediction_audit (
    patient_id TEXT PRIMARY KEY,
    cohort_group TEXT NOT NULL,
    actual_readmitted INT NOT NULL,
    baseline_pred INT NOT NULL,
    candidate_pred INT NOT NULL,
    candidate_prob DOUBLE PRECISION NOT NULL
);
