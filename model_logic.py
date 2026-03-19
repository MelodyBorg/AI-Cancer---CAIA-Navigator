"""
model_logic.py
Prototype risk model for CAIA Navigator.
Uses a transparent weighted scoring approach with rule-based driver explanations.
All logic is illustrative and applied to synthetic data only.
"""

import pandas as pd
import numpy as np
from data_generator import get_top_drivers, get_risk_tier, DRIVER_WEIGHTS


def score_patient(row: dict) -> dict:
    """
    Compute and return a full risk profile for a single patient (as dict/Series).
    Returns updated risk score, tier, top drivers, and intervention simulation.
    """
    from data_generator import _compute_risk_score

    score = _compute_risk_score(
        days_since=row.get("days_since_abnormal_result", 0),
        ref_incomplete=row.get("referral_incomplete_flag", 0),
        ins_delay=row.get("insurance_delay_flag", 0),
        no_show=row.get("prior_no_show_flag", 0),
        transport=row.get("transportation_risk_flag", 0),
        lang_barrier=row.get("language_barrier_flag", 0),
        portal_inactive=row.get("portal_inactive_flag", 0),
        missed=row.get("missed_appointments_last_90d", 0),
        frag=row.get("care_fragmentation_flag", 0),
        auth_pending=row.get("authorization_pending_flag", 0),
        social=row.get("social_risk_score", 0),
        comorbidity=row.get("comorbidity_score", 0),
        stage_idx=row.get("stage_index", 0),
        housing=row.get("housing_instability_flag", 0),
    )
    tier, color = get_risk_tier(score)
    drivers = get_top_drivers(row)
    return {
        "score": round(score, 3),
        "tier": tier,
        "color": color,
        "top_drivers": drivers,
    }


def simulate_intervention(row: dict, action_type: str) -> dict:
    """
    Simulate the impact of a completed navigator intervention on risk score.
    Returns the new score and delta.
    """
    simulated = dict(row)
    reductions = {
        "Completed navigator outreach":       {"portal_inactive_flag": 0, "prior_no_show_flag": 0},
        "Referral escalated":                 {"referral_incomplete_flag": 0},
        "Transportation connected":           {"transportation_risk_flag": 0},
        "Insurance / auth resolved":          {"insurance_delay_flag": 0, "authorization_pending_flag": 0},
        "Interpreter arranged":               {"language_barrier_flag": 0},
        "Social work connected":              {"social_risk_score": max(0, row.get("social_risk_score",0)-2),
                                               "housing_instability_flag": 0},
        "Appointment rescheduled":            {"missed_appointments_last_90d": max(0, row.get("missed_appointments_last_90d",0)-2)},
        "Care navigation assigned":           {"care_fragmentation_flag": 0},
    }
    changes = reductions.get(action_type, {})
    for k, v in changes.items():
        simulated[k] = v

    new_profile = score_patient(simulated)
    original_score = row.get("delay_risk_score", 0.5)
    delta = round(original_score - new_profile["score"], 3)
    return {
        "new_score": new_profile["score"],
        "new_tier": new_profile["tier"],
        "new_color": new_profile["color"],
        "delta": delta,
        "reduction_pct": round((delta / original_score) * 100, 1) if original_score > 0 else 0,
    }


def get_model_explanation() -> dict:
    """
    Returns a structured explanation of the prototype model for the logic page.
    """
    return {
        "approach": "Transparent Weighted Rule-Based Scoring",
        "description": (
            "The prototype uses a transparent, weighted additive scoring model applied to "
            "synthetic patient profiles. Each risk factor is assigned an explicit weight "
            "based on navigational domain knowledge. The final score represents a simulated "
            "probability of care delay, mapped to four risk tiers: Low, Moderate, High, Critical."
        ),
        "factors": [
            {"factor": "Days since abnormal result", "weight": "22%",
             "rationale": "Longer time since finding correlates with higher delay risk"},
            {"factor": "Referral not completed",     "weight": "14%",
             "rationale": "Incomplete referral is a primary upstream failure point"},
            {"factor": "Insurance / authorization delay", "weight": "10%",
             "rationale": "Authorization issues are a leading cause of operational delay"},
            {"factor": "Prior no-show history",      "weight": "8%",
             "rationale": "No-show pattern predicts future appointment non-completion"},
            {"factor": "Transportation risk",        "weight": "8%",
             "rationale": "Lack of reliable transport directly causes missed appointments"},
            {"factor": "Language barrier",           "weight": "7%",
             "rationale": "Communication barriers increase disengagement risk"},
            {"factor": "Portal inactive",            "weight": "6%",
             "rationale": "Low portal engagement signals patient disengagement"},
            {"factor": "Missed appointments (90d)",  "weight": "7%",
             "rationale": "Recent missed visits indicate active care disruption"},
            {"factor": "Care fragmentation",         "weight": "6%",
             "rationale": "Multi-site or uncoordinated care increases handoff failure"},
            {"factor": "Authorization pending",      "weight": "6%",
             "rationale": "Pending auth creates active bottleneck in pathway"},
            {"factor": "Social risk score",          "weight": "5%",
             "rationale": "Composite social determinants elevate overall risk"},
            {"factor": "Housing instability",        "weight": "4%",
             "rationale": "Unstable housing disrupts engagement and follow-through"},
        ],
        "tiers": [
            {"tier": "Low",      "range": "0.00–0.34", "action": "Routine monitoring; no immediate escalation"},
            {"tier": "Moderate", "range": "0.35–0.59", "action": "Navigator check-in within 5 business days"},
            {"tier": "High",     "range": "0.60–0.79", "action": "Navigator outreach within 48 hours"},
            {"tier": "Critical", "range": "0.80–1.00", "action": "Same-day navigator escalation required"},
        ],
        "federated_context": (
            "In the full CAIA deployment vision, this scoring model would be trained locally "
            "at each participating hospital using de-identified operational EHR data. "
            "Only model parameters (weights/gradients) — never raw patient data — would be "
            "shared across institutions via CAIA's federated learning infrastructure. "
            "This enables the model to learn from diverse patient populations and "
            "barrier patterns across top cancer centers, improving generalizability "
            "and equity while preserving patient privacy."
        ),
    }
