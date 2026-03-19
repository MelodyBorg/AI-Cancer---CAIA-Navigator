"""
data_generator.py
Generates a realistic synthetic patient dataset for CAIA Navigator.
All data is entirely fictional and used for demonstration purposes only.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
import hashlib

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

# ─── Constants ────────────────────────────────────────────────────────────────

CANCER_TYPES = [
    "Lung", "Breast", "Colorectal", "Prostate",
    "Hematologic", "Gynecologic", "Gastrointestinal"
]

CANCER_WEIGHTS = [0.18, 0.22, 0.14, 0.14, 0.10, 0.12, 0.10]

JOURNEY_STAGES = [
    "Abnormal Finding Detected",
    "Referral Ordered",
    "Specialist Consult Scheduled",
    "Specialist Consult Completed",
    "Diagnostic Workup Ordered",
    "Biopsy / Pathology Ordered",
    "Pathology Results Pending",
    "Treatment Planning",
    "Treatment Start",
]

LANGUAGES = ["English", "Spanish", "Mandarin", "Portuguese", "Haitian Creole", "Arabic", "French"]
LANG_WEIGHTS = [0.62, 0.18, 0.06, 0.05, 0.04, 0.03, 0.02]

BARRIER_CATEGORIES = [
    "Scheduling Friction",
    "Transportation Access",
    "Language / Communication",
    "Insurance / Authorization",
    "Low Engagement / Missed Follow-Up",
    "Social Complexity",
    "Care Fragmentation",
    "Diagnostic Backlog",
    "Psychosocial Support Need",
]

INSURANCE_TYPES = ["Medicare", "Medicaid", "Commercial", "Uninsured", "Medicare Advantage", "Other"]
INSURANCE_WEIGHTS = [0.28, 0.22, 0.30, 0.07, 0.10, 0.03]

SEX = ["Female", "Male", "Non-binary / Other"]
SEX_WEIGHTS = [0.52, 0.44, 0.04]

# ─── Risk→Action mapping (used in recommendations.py too) ───────────────────

RECOMMENDED_ACTIONS = {
    "Scheduling Friction":              "Escalate to scheduling — priority consult slot needed",
    "Transportation Access":            "Connect patient to transportation assistance program",
    "Language / Communication":         "Initiate outreach in preferred language with interpreter support",
    "Insurance / Authorization":        "Notify authorization team — flag for expedited review",
    "Low Engagement / Missed Follow-Up":"Navigator phone outreach within 24 hours",
    "Social Complexity":                "Route to social worker — multi-barrier support plan",
    "Care Fragmentation":               "Assign navigator to consolidate care pathway",
    "Diagnostic Backlog":               "Escalate to diagnostic scheduling for priority slot",
    "Psychosocial Support Need":        "Refer to oncology social work and patient support services",
}

RISK_TIER_LABELS = {
    (0.00, 0.35): ("Low",      "#27ae60"),
    (0.35, 0.60): ("Moderate", "#f39c12"),
    (0.60, 0.80): ("High",     "#e67e22"),
    (0.80, 1.01): ("Critical", "#c0392b"),
}


def get_risk_tier(score):
    for (lo, hi), (label, color) in RISK_TIER_LABELS.items():
        if lo <= score < hi:
            return label, color
    return "Low", "#27ae60"


def make_patient_id(i):
    raw = f"PT-{i:04d}-{SEED}"
    return "PT-" + hashlib.md5(raw.encode()).hexdigest()[:6].upper()


# ─── Core generator ──────────────────────────────────────────────────────────

def generate_patients(n=250):
    rows = []
    base_date = datetime(2024, 10, 1)

    for i in range(n):
        pid = make_patient_id(i)
        age = int(np.clip(np.random.normal(62, 14), 25, 92))
        sex = np.random.choice(SEX, p=SEX_WEIGHTS)
        language = np.random.choice(LANGUAGES, p=LANG_WEIGHTS)
        cancer_type = np.random.choice(CANCER_TYPES, p=CANCER_WEIGHTS)
        insurance = np.random.choice(INSURANCE_TYPES, p=INSURANCE_WEIGHTS)

        # ── Journey timing ──────────────────────────────────────────────────
        stage_idx = np.random.choice(range(len(JOURNEY_STAGES)),
                                     p=[0.06, 0.10, 0.14, 0.18, 0.16, 0.14, 0.10, 0.08, 0.04])
        current_stage = JOURNEY_STAGES[stage_idx]

        days_since_abnormal = int(np.clip(np.random.exponential(38), 3, 180))
        days_to_consult     = int(np.clip(np.random.normal(18, 10), 2, 90))  if stage_idx >= 2 else None
        days_to_biopsy      = int(np.clip(np.random.normal(30, 14), 5, 120)) if stage_idx >= 5 else None
        days_to_pathology   = int(np.clip(np.random.normal(14, 7),  3, 60))  if stage_idx >= 6 else None
        days_to_tx_plan     = int(np.clip(np.random.normal(22, 10), 5, 90))  if stage_idx >= 7 else None
        days_to_tx_start    = int(np.clip(np.random.normal(35, 18), 7, 150)) if stage_idx >= 8 else None

        # ── Barrier flags ───────────────────────────────────────────────────
        transportation_risk   = int(np.random.random() < 0.24)
        language_barrier      = int(language != "English" and np.random.random() < 0.68)
        insurance_delay       = int(insurance in ["Medicaid","Uninsured","Other"] and np.random.random() < 0.45
                                    or np.random.random() < 0.12)
        prior_no_show         = int(np.random.random() < 0.30)
        portal_inactive       = int(np.random.random() < 0.38)
        referral_incomplete   = int(stage_idx <= 2 and np.random.random() < 0.35)
        authorization_pending = int(np.random.random() < 0.22)
        care_fragmentation    = int(np.random.random() < 0.20)
        support_system_risk   = int(np.random.random() < 0.28)
        housing_instability   = int(np.random.random() < 0.15)
        food_insecurity       = int(np.random.random() < 0.18)
        employment_constraint = int(np.random.random() < 0.22)

        missed_appts = int(np.clip(np.random.poisson(prior_no_show * 1.8), 0, 8))
        comorbidity  = int(np.clip(np.random.poisson(1.5), 0, 6))
        social_risk  = (transportation_risk + language_barrier + support_system_risk
                        + housing_instability + food_insecurity + employment_constraint)

        abnormal_imaging = int(np.random.random() < 0.78)
        abnormal_lab     = int(np.random.random() < 0.55)

        # ── Risk scoring (hybrid) ───────────────────────────────────────────
        score = _compute_risk_score(
            days_since_abnormal, referral_incomplete, insurance_delay,
            prior_no_show, transportation_risk, language_barrier,
            portal_inactive, missed_appts, care_fragmentation,
            authorization_pending, social_risk, comorbidity,
            stage_idx, housing_instability
        )
        delay_outcome = int(score > 0.55 or (score > 0.40 and np.random.random() < 0.45))

        risk_tier, _ = get_risk_tier(score)

        # ── Barrier classification ──────────────────────────────────────────
        primary_barrier, secondary_barrier = _classify_barriers(
            referral_incomplete, transportation_risk, language_barrier,
            insurance_delay, prior_no_show, portal_inactive,
            care_fragmentation, social_risk, housing_instability,
            authorization_pending, missed_appts, stage_idx
        )

        recommended_action = RECOMMENDED_ACTIONS.get(primary_barrier,
                                                       "Navigator review — multi-factor risk")

        nav_priority = (
            "🔴 Critical" if risk_tier == "Critical" else
            "🟠 High"     if risk_tier == "High"     else
            "🟡 Moderate" if risk_tier == "Moderate" else
            "🟢 Routine"
        )

        # ── Event timeline ──────────────────────────────────────────────────
        event_date = base_date - timedelta(days=days_since_abnormal)

        rows.append({
            "patient_id":                  pid,
            "age":                         age,
            "sex":                         sex,
            "preferred_language":          language,
            "insurance_type":              insurance,
            "suspected_cancer_type":       cancer_type,
            "current_stage":               current_stage,
            "stage_index":                 stage_idx,
            "days_since_abnormal_result":  days_since_abnormal,
            "abnormal_imaging_flag":       abnormal_imaging,
            "abnormal_lab_flag":           abnormal_lab,
            "referral_status":             "Incomplete" if referral_incomplete else "Placed",
            "referral_incomplete_flag":    referral_incomplete,
            "specialist_consult_status":   _consult_status(stage_idx),
            "biopsy_status":               _biopsy_status(stage_idx),
            "pathology_status":            _path_status(stage_idx),
            "treatment_plan_status":       _tx_plan_status(stage_idx),
            "treatment_start_status":      _tx_start_status(stage_idx),
            "days_to_consult":             days_to_consult,
            "days_to_biopsy":              days_to_biopsy,
            "days_to_pathology":           days_to_pathology,
            "days_to_treatment_plan":      days_to_tx_plan,
            "days_to_treatment_start":     days_to_tx_start,
            "missed_appointments_last_90d":missed_appts,
            "prior_no_show_flag":          prior_no_show,
            "portal_inactive_flag":        portal_inactive,
            "transportation_risk_flag":    transportation_risk,
            "language_barrier_flag":       language_barrier,
            "insurance_delay_flag":        insurance_delay,
            "social_risk_score":           social_risk,
            "comorbidity_score":           comorbidity,
            "support_system_risk_flag":    support_system_risk,
            "housing_instability_flag":    housing_instability,
            "food_insecurity_flag":        food_insecurity,
            "employment_constraint_flag":  employment_constraint,
            "authorization_pending_flag":  authorization_pending,
            "care_fragmentation_flag":     care_fragmentation,
            "delay_outcome_flag":          delay_outcome,
            "delay_risk_score":            round(score, 3),
            "delay_risk_tier":             risk_tier,
            "primary_barrier_category":    primary_barrier,
            "secondary_barrier_category":  secondary_barrier,
            "recommended_next_action":     recommended_action,
            "navigator_priority":          nav_priority,
            "first_event_date":            event_date.strftime("%Y-%m-%d"),
        })

    return pd.DataFrame(rows)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _compute_risk_score(days_since, ref_incomplete, ins_delay, no_show,
                        transport, lang_barrier, portal_inactive, missed,
                        frag, auth_pending, social, comorbidity, stage_idx, housing):
    """
    Transparent weighted rule-based score mapped to [0,1].
    Each factor has an explicit weight so results are interpretable.
    """
    s = 0.0
    s += min(days_since / 90, 1.0)  * 0.26
    s += ref_incomplete              * 0.18
    s += ins_delay                   * 0.13
    s += no_show                     * 0.11
    s += transport                   * 0.10
    s += lang_barrier                * 0.09
    s += portal_inactive             * 0.08
    s += min(missed / 4, 1.0)       * 0.09
    s += frag                        * 0.08
    s += auth_pending                * 0.08
    s += min(social / 3, 1.0)       * 0.07
    s += housing                     * 0.06
    s += min(comorbidity / 5, 1.0)  * 0.04
    # Stage stall: early stages with high days = higher risk
    if stage_idx <= 3:
        s += min(days_since / 60, 1.0) * 0.08
    # Interaction: multiple flags compound risk
    if no_show and transport:
        s += 0.06
    if ref_incomplete and ins_delay:
        s += 0.05
    if lang_barrier and portal_inactive:
        s += 0.04
    # Add small noise for realism
    s += np.random.uniform(-0.04, 0.04)
    return float(np.clip(s, 0.05, 0.97))


def _classify_barriers(ref_inc, transport, lang, ins, no_show, portal,
                        frag, social, housing, auth, missed, stage_idx):
    """Priority-ordered barrier classification."""
    candidates = []
    if ref_inc and stage_idx <= 2:
        candidates.append(("Scheduling Friction", 5))
    if lang:
        candidates.append(("Language / Communication", 4))
    if transport and (no_show or missed > 1):
        candidates.append(("Transportation Access", 4))
    if ins or auth:
        candidates.append(("Insurance / Authorization", 3))
    if missed > 2 or (no_show and portal):
        candidates.append(("Low Engagement / Missed Follow-Up", 3))
    if social >= 3 or housing:
        candidates.append(("Social Complexity", 3))
    if frag:
        candidates.append(("Care Fragmentation", 2))
    if stage_idx in [5, 6]:
        candidates.append(("Diagnostic Backlog", 2))
    if social >= 2 and (no_show or portal):
        candidates.append(("Psychosocial Support Need", 1))
    if transport:
        candidates.append(("Transportation Access", 2))
    if not candidates:
        candidates.append(("Scheduling Friction", 1))

    candidates_sorted = sorted(candidates, key=lambda x: -x[1])
    primary = candidates_sorted[0][0]
    secondary = candidates_sorted[1][0] if len(candidates_sorted) > 1 else None
    if secondary == primary:
        secondary = candidates_sorted[2][0] if len(candidates_sorted) > 2 else None
    return primary, secondary


def _consult_status(idx):
    if idx < 2: return "Not Scheduled"
    if idx == 2: return "Scheduled"
    return "Completed"

def _biopsy_status(idx):
    if idx < 5: return "Not Ordered"
    if idx == 5: return "Ordered — Pending"
    return "Completed"

def _path_status(idx):
    if idx < 6: return "Not Available"
    if idx == 6: return "Pending"
    return "Resulted"

def _tx_plan_status(idx):
    if idx < 7: return "Not Initiated"
    if idx == 7: return "In Progress"
    return "Finalized"

def _tx_start_status(idx):
    if idx < 8: return "Not Started"
    return "Initiated"


# ─── Driver factor labels (for explainability) ──────────────────────────────

DRIVER_LABELS = {
    "days_since_abnormal_result":   "Days since abnormal result (elevated)",
    "referral_incomplete_flag":     "Referral not yet completed",
    "insurance_delay_flag":         "Insurance / authorization issue active",
    "prior_no_show_flag":           "Prior no-show history",
    "transportation_risk_flag":     "Transportation access barrier",
    "language_barrier_flag":        "Language / communication barrier",
    "portal_inactive_flag":         "Patient portal inactive",
    "missed_appointments_last_90d": "Missed appointments in last 90 days",
    "care_fragmentation_flag":      "Care fragmentation indicator",
    "authorization_pending_flag":   "Prior authorization pending",
    "social_risk_score":            "Elevated social risk score",
    "housing_instability_flag":     "Housing instability indicator",
}

DRIVER_WEIGHTS = {
    "days_since_abnormal_result":   0.22,
    "referral_incomplete_flag":     0.14,
    "insurance_delay_flag":         0.10,
    "prior_no_show_flag":           0.08,
    "transportation_risk_flag":     0.08,
    "language_barrier_flag":        0.07,
    "portal_inactive_flag":         0.06,
    "missed_appointments_last_90d": 0.07,
    "care_fragmentation_flag":      0.06,
    "authorization_pending_flag":   0.06,
    "social_risk_score":            0.05,
    "housing_instability_flag":     0.04,
}


def get_top_drivers(patient_row, n=4):
    """Return top N driving factors as (label, contribution) pairs."""
    drivers = []
    for col, weight in DRIVER_WEIGHTS.items():
        val = patient_row.get(col, 0)
        if val is None:
            continue
        if col == "days_since_abnormal_result":
            contribution = min(float(val) / 120, 1.0) * weight
        elif col in ("missed_appointments_last_90d", "social_risk_score"):
            contribution = min(float(val) / 5, 1.0) * weight
        else:
            contribution = float(val) * weight
        if contribution > 0.01:
            drivers.append((DRIVER_LABELS[col], round(contribution, 3)))
    drivers.sort(key=lambda x: -x[1])
    # Ensure at least one driver is always returned
    if not drivers:
        days = patient_row.get("days_since_abnormal_result", 0)
        drivers.append((DRIVER_LABELS["days_since_abnormal_result"],
                        round(min(float(days) / 90, 1.0) * DRIVER_WEIGHTS["days_since_abnormal_result"], 3)))
    return drivers[:n]
