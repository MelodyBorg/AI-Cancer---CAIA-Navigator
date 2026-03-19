"""
recommendations.py
Rule-based recommendation engine for CAIA Navigator.
Maps risk profiles to action packages. All logic is illustrative.
"""

from data_generator import get_top_drivers


# ─── Full action packages by barrier category ─────────────────────────────────

ACTION_PACKAGES = {
    "Scheduling Friction": {
        "actions": [
            "Escalate referral to scheduling team — priority consult slot required",
            "Navigator outreach within 24 hours to confirm appointment",
            "Verify patient received appointment confirmation",
            "Document in EHR: referral re-initiated with priority flag",
        ],
        "urgency": "High — escalate within 24 hours",
        "rationale": (
            "Patient has an incomplete or stalled referral with elevated days since abnormal finding. "
            "Scheduling friction is the primary bottleneck preventing care progression."
        ),
        "outreach_channel": "Phone call preferred",
    },
    "Transportation Access": {
        "actions": [
            "Connect patient to hospital transportation assistance program",
            "Offer ride-share voucher or community van scheduling",
            "Switch to telehealth for initial consult if clinically appropriate",
            "Schedule navigator phone follow-up 48 hours before appointment",
        ],
        "urgency": "High — arrange support before next appointment",
        "rationale": (
            "Patient has a documented transportation access barrier combined with a history of "
            "missed appointments. Physical access to care is the primary delay driver."
        ),
        "outreach_channel": "Phone call in preferred language",
    },
    "Language / Communication": {
        "actions": [
            "Schedule interpreter-supported phone outreach in patient's preferred language",
            "Send plain-language written materials in preferred language",
            "Flag for bilingual navigator assignment if available",
            "Document language preference and interpreter use in care record",
        ],
        "urgency": "High — language-matched contact within 48 hours",
        "rationale": (
            "Language barrier is reducing engagement and comprehension of next steps. "
            "All outreach must be conducted in the patient's preferred language with interpreter support."
        ),
        "outreach_channel": "Interpreter-supported phone call",
    },
    "Insurance / Authorization": {
        "actions": [
            "Notify authorization team — flag case for expedited review",
            "Initiate peer-to-peer review request if prior auth denied",
            "Assign navigator to track authorization status daily",
            "Brief patient on expected timeline and appeal rights",
        ],
        "urgency": "Urgent — authorization team contact same day",
        "rationale": (
            "Insurance delay or pending prior authorization is creating an active bottleneck. "
            "Expedited review can prevent treatment delay."
        ),
        "outreach_channel": "Direct authorization team notification + patient call",
    },
    "Low Engagement / Missed Follow-Up": {
        "actions": [
            "Navigator phone outreach within 24 hours — warm call, not automated",
            "Assess barriers to engagement (transportation, fear, competing priorities)",
            "Simplify upcoming appointment instructions — single clear next step",
            "Flag for patient support team if engagement does not improve",
        ],
        "urgency": "High — contact within 24 hours",
        "rationale": (
            "Multiple missed appointments and low portal activity indicate active disengagement. "
            "Direct human outreach is more effective than portal or automated reminders."
        ),
        "outreach_channel": "Warm navigator phone call",
    },
    "Social Complexity": {
        "actions": [
            "Route to oncology social worker for multi-barrier assessment",
            "Complete SDOH screening if not yet documented",
            "Connect to community health worker for social needs navigation",
            "Coordinate housing, food, or financial assistance resources as indicated",
        ],
        "urgency": "High — social work referral within 48 hours",
        "rationale": (
            "Patient has multiple social determinants of health risk indicators. "
            "Social barriers are compounding clinical delays and require dedicated navigation support."
        ),
        "outreach_channel": "Social worker referral + navigator check-in",
    },
    "Care Fragmentation": {
        "actions": [
            "Assign single dedicated navigator to consolidate all care team communication",
            "Generate patient-friendly care pathway summary document",
            "Schedule care coordination call between primary oncology team and specialists",
            "Clarify single point of contact for patient questions",
        ],
        "urgency": "Moderate — coordination within 3 business days",
        "rationale": (
            "Care is fragmented across multiple teams or sites without clear coordination ownership. "
            "Assigning a single navigator reduces communication gaps."
        ),
        "outreach_channel": "Navigator-led care coordination call",
    },
    "Diagnostic Backlog": {
        "actions": [
            "Escalate to diagnostic imaging or pathology scheduling for priority slot",
            "Navigator to track pending orders and follow up with ordering team",
            "Alert physician champion if biopsy or pathology result is >14 days overdue",
            "Document escalation in EHR with timestamp",
        ],
        "urgency": "High — diagnostic escalation same day",
        "rationale": (
            "Patient is awaiting diagnostic workup with elevated time since last critical event. "
            "Diagnostic backlog is the primary care progression barrier."
        ),
        "outreach_channel": "Diagnostic team escalation + patient notification",
    },
    "Psychosocial Support Need": {
        "actions": [
            "Refer to oncology social work and cancer support services",
            "Offer connection to patient navigation peer support program",
            "Schedule follow-up call to assess emotional readiness to engage in care",
            "Provide clear written materials on what to expect next",
        ],
        "urgency": "Moderate — referral within 48 hours",
        "rationale": (
            "Psychosocial factors including fear, anxiety, or emotional burden are likely "
            "contributing to disengagement from care. Support services can remove this barrier."
        ),
        "outreach_channel": "Social work referral + warm navigator call",
    },
}


def get_action_package(patient_row: dict) -> dict:
    """
    Return a full recommendation package for a patient based on their barrier profile.
    """
    primary = patient_row.get("primary_barrier_category", "Scheduling Friction")
    secondary = patient_row.get("secondary_barrier_category")
    score = patient_row.get("delay_risk_score", 0.5)
    tier = patient_row.get("delay_risk_tier", "Moderate")
    drivers = get_top_drivers(patient_row)

    package = ACTION_PACKAGES.get(primary, ACTION_PACKAGES["Scheduling Friction"]).copy()

    # Secondary actions
    secondary_actions = []
    if secondary and secondary in ACTION_PACKAGES:
        sec_pkg = ACTION_PACKAGES[secondary]
        secondary_actions = sec_pkg["actions"][:2]

    # Urgency override for critical
    if tier == "Critical":
        package["urgency"] = "⚠️ CRITICAL — Same-day escalation required"
    elif tier == "Low":
        package["urgency"] = "Routine — Review within 5 business days"

    return {
        "primary_barrier": primary,
        "secondary_barrier": secondary,
        "risk_score": score,
        "risk_tier": tier,
        "top_drivers": drivers,
        "primary_actions": package["actions"],
        "secondary_actions": secondary_actions,
        "urgency": package["urgency"],
        "rationale": package["rationale"],
        "outreach_channel": package["outreach_channel"],
    }


def generate_navigator_note(patient_row: dict) -> str:
    """Generate a synthetic navigator note for the patient detail view."""
    name_init = f"Patient {patient_row.get('patient_id','')[:8]}"
    cancer = patient_row.get("suspected_cancer_type", "unspecified")
    stage = patient_row.get("current_stage", "unknown stage")
    days = patient_row.get("days_since_abnormal_result", 0)
    primary = patient_row.get("primary_barrier_category", "barrier unknown")
    tier = patient_row.get("delay_risk_tier", "Moderate")
    action = patient_row.get("recommended_next_action", "review required")
    lang = patient_row.get("preferred_language", "English")
    missed = patient_row.get("missed_appointments_last_90d", 0)

    lang_note = (f" Preferred language is {lang} — interpreter-supported outreach required."
                 if lang != "English" else "")
    missed_note = (f" Patient has {missed} missed appointment(s) in the last 90 days."
                   if missed > 0 else "")

    note = (
        f"[Synthetic Navigator Note — Demo Only]\n\n"
        f"{name_init} is a synthetic patient profile currently at: {stage}. "
        f"Suspected cancer type: {cancer.lower()}. "
        f"Abnormal finding documented {days} days ago. "
        f"Current simulated risk tier: {tier}. "
        f"Primary identified barrier: {primary}.{missed_note}{lang_note}\n\n"
        f"Recommended action: {action}. "
        f"Navigator should initiate contact and document outcome in care coordination system. "
        f"This note is auto-generated by CAIA Navigator prototype logic for demonstration purposes only."
    )
    return note


def generate_patient_communication(patient_row: dict) -> dict:
    """
    Generate a plain-language patient outreach message sample.
    Returns English and, if applicable, a note about language support.
    """
    stage = patient_row.get("current_stage", "your care")
    cancer = patient_row.get("suspected_cancer_type", "your condition")
    lang = patient_row.get("preferred_language", "English")

    english_msg = (
        f"Hello, this is a message from your care navigation team. "
        f"We are reaching out because we want to make sure you have "
        f"the support you need for the next steps in your care related to {cancer.lower()} evaluation. "
        f"Your current step is: {stage}. "
        f"A member of your care team will be contacting you shortly to help you "
        f"understand your next appointment and answer any questions you have. "
        f"Please don't hesitate to reach out to us — we are here to help. "
        f"[Simulated message — for demonstration purposes only]"
    )

    lang_note = None
    if lang != "English":
        lang_note = (
            f"⚠️ Patient's preferred language is {lang}. "
            f"In a real deployment, this message would be delivered via a certified "
            f"interpreter or translated by a qualified medical translator. "
            f"Auto-translation should NOT be used for clinical communication."
        )

    return {
        "english_version": english_msg,
        "language_note": lang_note,
        "preferred_language": lang,
    }
