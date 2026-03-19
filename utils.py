"""
utils.py
Shared utility functions for CAIA Navigator.
"""

import pandas as pd
import streamlit as st


TIER_COLORS = {
    "Critical": "#c0392b",
    "High":     "#e67e22",
    "Moderate": "#f39c12",
    "Low":      "#27ae60",
}

TIER_BG = {
    "Critical": "#fdf0f0",
    "High":     "#fef5ec",
    "Moderate": "#fefce8",
    "Low":      "#f0fdf4",
}

STAGE_ORDER = [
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


def tier_badge(tier: str) -> str:
    """Return an HTML badge for a risk tier."""
    color = TIER_COLORS.get(tier, "#888")
    bg = TIER_BG.get(tier, "#f9f9f9")
    return (
        f'<span style="background:{bg};color:{color};border:1.5px solid {color};'
        f'padding:2px 10px;border-radius:12px;font-size:12px;font-weight:600;">'
        f'{tier}</span>'
    )


def score_bar_html(score: float, tier: str) -> str:
    """Return an HTML risk score bar."""
    color = TIER_COLORS.get(tier, "#888")
    pct = int(score * 100)
    return (
        f'<div style="display:flex;align-items:center;gap:8px;">'
        f'<div style="flex:1;background:#eee;border-radius:6px;height:10px;">'
        f'<div style="width:{pct}%;background:{color};border-radius:6px;height:10px;"></div>'
        f'</div>'
        f'<span style="font-size:13px;font-weight:600;color:{color};">{score:.2f}</span>'
        f'</div>'
    )


def kpi_card(label: str, value, delta: str = None, color: str = "#0C1B33") -> str:
    """Return an HTML KPI card."""
    delta_html = ""
    if delta:
        delta_color = "#c0392b" if delta.startswith("+") else "#27ae60"
        delta_html = f'<div style="font-size:12px;color:{delta_color};margin-top:2px;">{delta}</div>'
    return (
        f'<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:10px;'
        f'padding:18px 20px;box-shadow:0 1px 4px rgba(0,0,0,0.06);">'
        f'<div style="font-size:12px;color:#718096;font-weight:500;text-transform:uppercase;'
        f'letter-spacing:0.05em;margin-bottom:6px;">{label}</div>'
        f'<div style="font-size:26px;font-weight:700;color:{color};">{value}</div>'
        f'{delta_html}'
        f'</div>'
    )


def disclaimer_banner():
    """Render the persistent demo disclaimer."""
    st.markdown(
        '<div style="background:#fef3cd;border:1px solid #ffd966;border-radius:8px;'
        'padding:10px 16px;margin-bottom:16px;font-size:13px;color:#7d4e00;">'
        '⚠️ <strong>Demo Only.</strong> Uses synthetic data and simulated predictions. '
        'Not for clinical decision making. All patient profiles are entirely fictional.'
        '</div>',
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str = None):
    """Render a styled section header."""
    st.markdown(f"### {title}")
    if subtitle:
        st.markdown(
            f'<p style="color:#718096;font-size:14px;margin-top:-10px;">{subtitle}</p>',
            unsafe_allow_html=True,
        )


def format_days(d):
    if d is None or (isinstance(d, float) and pd.isna(d)):
        return "—"
    return f"{int(d)}d"


def stage_progress_html(current_stage: str) -> str:
    """Render a compact stage progress bar."""
    idx = STAGE_ORDER.index(current_stage) if current_stage in STAGE_ORDER else 0
    stages_html = ""
    for i, stage in enumerate(STAGE_ORDER):
        if i < idx:
            bg, color, fw = "#028090", "#028090", "600"
            dot = "✓"
        elif i == idx:
            bg, color, fw = "#e67e22", "#e67e22", "700"
            dot = "●"
        else:
            bg, color, fw = "#e2e8f0", "#a0aec0", "400"
            dot = "○"
        stages_html += (
            f'<div style="display:flex;flex-direction:column;align-items:center;'
            f'flex:1;min-width:0;">'
            f'<div style="font-size:11px;color:{color};font-weight:{fw};'
            f'text-align:center;line-height:1.2;">{dot}</div>'
            f'<div style="font-size:9px;color:{color};text-align:center;'
            f'margin-top:2px;line-height:1.2;overflow:hidden;word-break:break-word;">'
            f'{stage}</div>'
            f'</div>'
        )
    return (
        f'<div style="display:flex;align-items:flex-start;gap:2px;'
        f'padding:12px;background:#f8fafc;border-radius:8px;border:1px solid #e2e8f0;">'
        f'{stages_html}'
        f'</div>'
    )


def barrier_pill(barrier: str, is_primary: bool = True) -> str:
    if not barrier:
        return ""
    if is_primary:
        return (
            f'<span style="background:#eef2ff;color:#3730a3;border:1px solid #c7d2fe;'
            f'padding:3px 10px;border-radius:12px;font-size:12px;font-weight:600;">'
            f'{barrier}</span>'
        )
    return (
        f'<span style="background:#f1f5f9;color:#475569;border:1px solid #cbd5e1;'
        f'padding:3px 10px;border-radius:12px;font-size:12px;">'
        f'{barrier}</span>'
    )
