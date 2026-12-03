"""Paired clinical readmission flip-matrix, McNemar test, and calibration auditor."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any

from .config import AuditPolicy


@dataclass(frozen=True)
class PairedPred:
    patient_id: str
    actual: int
    base_pred: int
    cand_pred: int
    cand_prob: float


def build_paired_predictions(policy: AuditPolicy) -> list[PairedPred]:
    """Generate paired predictions where accuracy rises while flips spike."""
    policy.validate()
    rng = random.Random(policy.seed)
    preds: list[PairedPred] = []
    for i in range(policy.sample_size):
        actual = 1 if (i % 3 == 0) else 0
        if i < 20:
            # Candidate fixes baseline error
            base_p, cand_p = 1 - actual, actual
        elif 20 <= i < 36:
            # Candidate introduces new error where baseline was right
            base_p, cand_p = actual, 1 - actual
        elif 36 <= i < 52:
            # Both wrong
            base_p, cand_p = 1 - actual, 1 - actual
        else:
            # Both right
            base_p, cand_p = actual, actual
        prob = 0.82 if cand_p == 1 else 0.18
        preds.append(PairedPred(f"PAT-{i:04d}", actual, base_p, cand_p, prob))
    return preds


def audit_paired_flips(preds: list[PairedPred]) -> dict[str, Any]:
    """Compute accuracy delta, symmetric flip rate, and McNemar chi2."""
    if not preds:
        raise ValueError("preds cannot be empty")
    n = len(preds)
    base_acc = round(sum(1 for p in preds if p.base_pred == p.actual) / n * 100.0, 2)
    cand_acc = round(sum(1 for p in preds if p.cand_pred == p.actual) / n * 100.0, 2)
    b_only = sum(1 for p in preds if p.base_pred == p.actual and p.cand_pred != p.actual)
    c_only = sum(1 for p in preds if p.base_pred != p.actual and p.cand_pred == p.actual)
    flips = sum(1 for p in preds if p.base_pred != p.cand_pred)
    flip_rate_pct = round((flips / n) * 100.0, 2)
    denom = b_only + c_only
    chi2 = round(((abs(b_only - c_only) - 1.0) ** 2) / denom, 4) if denom > 0 else 0.0
    significant = chi2 >= 3.841
    return {
        "patients": n,
        "baseline_accuracy_pct": base_acc,
        "candidate_accuracy_pct": cand_acc,
        "accuracy_delta_pct": round(cand_acc - base_acc, 2),
        "flipped_patients": flips,
        "flip_rate_pct": flip_rate_pct,
        "newly_correct": c_only,
        "newly_wrong": b_only,
        "mcnemar_chi2": chi2,
        "statistically_significant_95": significant,
    }


def run_full_audit(policy: AuditPolicy | None = None) -> dict[str, Any]:
    pol = policy or AuditPolicy()
    preds = build_paired_predictions(pol)
    res = audit_paired_flips(preds)
    return {
        "headline_metric_name": "flipped_patients",
        "headline_metric_value": res["flipped_patients"],
        "uncomfortable_finding": (
            f"Accuracy rose +{res['accuracy_delta_pct']}% while {res['flipped_patients']} "
            f"patients ({res['flip_rate_pct']}%) reversed risk tier "
            f"(McNemar chi2={res['mcnemar_chi2']})."
        ),
        "flip_audit": res,
        "resolution_floor_pct": round(100.0 / len(preds), 2),
    }
