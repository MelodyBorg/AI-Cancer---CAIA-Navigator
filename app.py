"""
app.py
CAIA Navigator — AI-Powered Cancer Navigation and Delay Prevention
Proof of Concept Demo | Synthetic Data Only | Not for Clinical Use

Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from data_generator import generate_patients, BARRIER_CATEGORIES, JOURNEY_STAGES
from model_logic import simulate_intervention, get_model_explanation
from recommendations import get_action_package, generate_navigator_note, generate_patient_communication
from utils import (
    tier_badge, score_bar_html, kpi_card, disclaimer_banner,
    section_header, format_days, stage_progress_html, barrier_pill,
    TIER_COLORS, STAGE_ORDER
)

# ─── Page config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="CAIA Navigator",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0C1B33;
        border-right: 1px solid #1a2e4a;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] .stRadio label {
        color: #cbd5e1 !important;
        font-size: 14px;
    }
    section[data-testid="stSidebar"] hr {
        border-color: #1a2e4a !important;
    }

    /* Cards */
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px 20px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    }

    /* Tables */
    .dataframe thead th {
        background: #0C1B33 !important;
        color: white !important;
        font-size: 12px !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .dataframe tbody tr:hover {
        background: #f0f9ff !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: #f8fafc;
        padding: 4px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 500;
        color: #64748b;
    }
    .stTabs [aria-selected="true"] {
        background: #0C1B33 !important;
        color: white !important;
    }

    /* Buttons */
    .stButton button {
        background: #028090;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        font-size: 13px;
        padding: 8px 20px;
        transition: background 0.2s;
    }
    .stButton button:hover {
        background: #016070;
        color: white;
    }

    /* Expander */
    .streamlit-expanderHeader {
        font-weight: 600;
        font-size: 14px;
        color: #0C1B33;
    }

    /* Hide Streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }

    /* Section dividers */
    .section-divider {
        border: none;
        border-top: 1px solid #e2e8f0;
        margin: 24px 0;
    }

    /* Info box */
    .info-box {
        background: #f0f9ff;
        border: 1px solid #bae6fd;
        border-left: 4px solid #0284c7;
        border-radius: 8px;
        padding: 14px 18px;
        font-size: 14px;
        color: #0c4a6e;
        line-height: 1.6;
    }

    .warning-box {
        background: #fffbeb;
        border: 1px solid #fde68a;
        border-left: 4px solid #f59e0b;
        border-radius: 8px;
        padding: 14px 18px;
        font-size: 14px;
        color: #78350f;
        line-height: 1.6;
    }

    /* Metric label override */
    [data-testid="stMetricLabel"] {
        font-size: 12px !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #718096 !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 28px !important;
        font-weight: 700 !important;
        color: #0C1B33 !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── Session state / data ─────────────────────────────────────────────────────

@st.cache_data
def load_data():
    return generate_patients(250)

df = load_data()

if "selected_patient_id" not in st.session_state:
    st.session_state.selected_patient_id = df[df["delay_risk_tier"] == "Critical"]["patient_id"].iloc[0]

if "intervention_done" not in st.session_state:
    st.session_state.intervention_done = {}

# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown(
        '<div style="padding:16px 0 8px 0;">'
        '<div style="font-size:20px;font-weight:700;color:#028090;letter-spacing:0.02em;">🧭 CAIA Navigator</div>'
        '<div style="font-size:11px;color:#64748b;margin-top:2px;line-height:1.4;">'
        'AI-Powered Cancer Navigation<br>& Delay Prevention</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    page = st.radio(
        "Navigation",
        options=[
            "📊  Overview Dashboard",
            "👥  Patient Queue",
            "🔍  Patient Detail",
            "⚡  Recommendation Engine",
            "📈  Executive Impact",
            "🧠  Model & Logic",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        '<div style="font-size:10px;color:#475569;line-height:1.6;">'
        '⚠️ <strong>Demo Only</strong><br>'
        'Synthetic data · Simulated predictions<br>'
        'Not for clinical decision making<br><br>'
        'JHGCC × AIC · Case Competition 2025'
        '</div>',
        unsafe_allow_html=True,
    )

# ─── Helper: clean page name ─────────────────────────────────────────────────

page_clean = page.split("  ", 1)[-1].strip()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

if page_clean == "Overview Dashboard":
    disclaimer_banner()

    # Header
    st.markdown(
        '<div style="margin-bottom:20px;">'
        '<h1 style="font-size:28px;font-weight:700;color:#0C1B33;margin-bottom:4px;">'
        '🧭 CAIA Navigator</h1>'
        '<p style="color:#718096;font-size:15px;margin:0;">'
        'AI-Powered Cancer Navigation &amp; Delay Prevention — Overview Dashboard</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── KPI Row ──────────────────────────────────────────────────────────────
    total = len(df)
    high_risk = len(df[df["delay_risk_tier"].isin(["High", "Critical"])])
    critical = len(df[df["delay_risk_tier"] == "Critical"])
    avg_days = int(df["days_since_abnormal_result"].mean())
    overdue = len(df[(df["missed_appointments_last_90d"] > 0) &
                     (df["delay_risk_tier"].isin(["High", "Critical"]))])
    needs_escalation = len(df[df["delay_risk_tier"] == "Critical"])

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric("Active Patients", f"{total:,}")
    with c2:
        st.metric("High / Critical Risk", f"{high_risk}", delta=f"+{critical} Critical", delta_color="inverse")
    with c3:
        st.metric("Avg Days Since Finding", f"{avg_days}d")
    with c4:
        st.metric("Overdue Follow-Ups", f"{overdue}", delta_color="inverse")
    with c5:
        st.metric("Needs Escalation", f"{needs_escalation}", delta_color="inverse")

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # ── Charts Row 1 ─────────────────────────────────────────────────────────
    col_a, col_b = st.columns([1, 1])

    with col_a:
        st.markdown("#### Patient Distribution by Risk Tier")
        tier_counts = df["delay_risk_tier"].value_counts().reindex(
            ["Critical", "High", "Moderate", "Low"], fill_value=0
        )
        fig_tier = go.Figure(go.Bar(
            x=tier_counts.index.tolist(),
            y=tier_counts.values.tolist(),
            marker_color=[TIER_COLORS.get(t, "#888") for t in tier_counts.index],
            text=tier_counts.values.tolist(),
            textposition="outside",
            textfont=dict(size=13, color="#0C1B33"),
        ))
        fig_tier.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(l=0, r=0, t=10, b=0),
            height=260,
            yaxis=dict(showgrid=True, gridcolor="#f0f0f0", title="Patients", titlefont=dict(size=12)),
            xaxis=dict(title="Risk Tier", titlefont=dict(size=12)),
            showlegend=False,
            font=dict(family="Inter", size=12),
        )
        st.plotly_chart(fig_tier, use_container_width=True, config={"displayModeBar": False})

    with col_b:
        st.markdown("#### Top Barrier Categories")
        barrier_counts = df["primary_barrier_category"].value_counts().head(7)
        fig_bar = go.Figure(go.Bar(
            y=barrier_counts.index.tolist(),
            x=barrier_counts.values.tolist(),
            orientation="h",
            marker_color="#028090",
            text=barrier_counts.values.tolist(),
            textposition="outside",
        ))
        fig_bar.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(l=0, r=30, t=10, b=0),
            height=260,
            xaxis=dict(showgrid=True, gridcolor="#f0f0f0", title="Patients"),
            yaxis=dict(title=""),
            showlegend=False,
            font=dict(family="Inter", size=11),
        )
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

    # ── Charts Row 2 ─────────────────────────────────────────────────────────
    col_c, col_d = st.columns([1, 1])

    with col_c:
        st.markdown("#### Average Delay Days by Pathway Stage")
        stage_days = (
            df.groupby("current_stage")["days_since_abnormal_result"]
            .mean()
            .reindex(STAGE_ORDER)
            .dropna()
        )
        fig_stage = go.Figure(go.Bar(
            x=stage_days.index.tolist(),
            y=[round(v, 1) for v in stage_days.values],
            marker_color=["#c0392b" if v > 45 else "#e67e22" if v > 30 else "#028090"
                          for v in stage_days.values],
            text=[f"{v:.0f}d" for v in stage_days.values],
            textposition="outside",
        ))
        fig_stage.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(l=0, r=0, t=10, b=80),
            height=280,
            yaxis=dict(showgrid=True, gridcolor="#f0f0f0", title="Avg Days"),
            xaxis=dict(title="", tickangle=-30, tickfont=dict(size=10)),
            showlegend=False,
            font=dict(family="Inter", size=11),
        )
        st.plotly_chart(fig_stage, use_container_width=True, config={"displayModeBar": False})

    with col_d:
        st.markdown("#### Risk Score Distribution")
        fig_hist = go.Figure(go.Histogram(
            x=df["delay_risk_score"],
            nbinsx=20,
            marker_color="#028090",
            marker_line=dict(color="white", width=1),
        ))
        fig_hist.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(l=0, r=0, t=10, b=0),
            height=280,
            xaxis=dict(title="Delay Risk Score (0–1)", tickformat=".1f",
                       showgrid=True, gridcolor="#f0f0f0"),
            yaxis=dict(title="Patients", showgrid=True, gridcolor="#f0f0f0"),
            shapes=[
                dict(type="line", x0=0.35, x1=0.35, y0=0, y1=1, yref="paper",
                     line=dict(color="#f39c12", width=1.5, dash="dot")),
                dict(type="line", x0=0.60, x1=0.60, y0=0, y1=1, yref="paper",
                     line=dict(color="#e67e22", width=1.5, dash="dot")),
                dict(type="line", x0=0.80, x1=0.80, y0=0, y1=1, yref="paper",
                     line=dict(color="#c0392b", width=1.5, dash="dot")),
            ],
            font=dict(family="Inter", size=12),
        )
        st.plotly_chart(fig_hist, use_container_width=True, config={"displayModeBar": False})

    # ── Scatter ───────────────────────────────────────────────────────────────
    st.markdown("#### Social Risk Score vs. Delay Risk Score")
    fig_scatter = px.scatter(
        df, x="social_risk_score", y="delay_risk_score",
        color="delay_risk_tier",
        color_discrete_map=TIER_COLORS,
        opacity=0.65,
        hover_data=["patient_id", "suspected_cancer_type", "primary_barrier_category"],
        size_max=8,
    )
    fig_scatter.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=0, r=0, t=10, b=0), height=300,
        xaxis=dict(title="Social Risk Score", showgrid=True, gridcolor="#f0f0f0"),
        yaxis=dict(title="Delay Risk Score", showgrid=True, gridcolor="#f0f0f0"),
        legend=dict(title="Risk Tier", orientation="h", y=-0.2),
        font=dict(family="Inter", size=12),
    )
    st.plotly_chart(fig_scatter, use_container_width=True, config={"displayModeBar": False})

    # ── How the model works ───────────────────────────────────────────────────
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    st.markdown("#### How the Model Works")
    st.markdown(
        '<div class="info-box">'
        '<strong>CAIA Navigator</strong> uses a transparent, weighted scoring model '
        'applied to synthetic patient profiles. Each patient is assessed across 12 operational '
        'and social risk factors — including time since abnormal finding, referral completion status, '
        'transportation access, language barriers, insurance friction, and social determinants of health. '
        'Factors are combined into a delay risk score (0–1), then mapped to a tier: '
        '<strong>Low / Moderate / High / Critical</strong>. '
        'The system then classifies the primary barrier category and generates a '
        'recommended action package for the care navigator. '
        '<em>All logic is illustrative. All data is synthetic. '
        'This prototype is not validated for clinical use.</em>'
        '</div>',
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — PATIENT QUEUE
# ══════════════════════════════════════════════════════════════════════════════

elif page_clean == "Patient Queue":
    disclaimer_banner()
    st.markdown(
        '<h2 style="font-size:24px;font-weight:700;color:#0C1B33;margin-bottom:4px;">'
        '👥 Patient Queue</h2>'
        '<p style="color:#718096;font-size:14px;margin-bottom:16px;">'
        'Prioritized list of synthetic patient profiles — sorted by delay risk. '
        'Select a patient to view detail.</p>',
        unsafe_allow_html=True,
    )

    # ── Filters ──────────────────────────────────────────────────────────────
    with st.expander("🔽 Filters", expanded=True):
        fc1, fc2, fc3, fc4 = st.columns(4)
        with fc1:
            tier_filter = st.multiselect(
                "Risk Tier",
                options=["Critical", "High", "Moderate", "Low"],
                default=["Critical", "High"],
            )
        with fc2:
            cancer_filter = st.multiselect(
                "Cancer Type",
                options=sorted(df["suspected_cancer_type"].unique()),
            )
        with fc3:
            barrier_filter = st.multiselect(
                "Primary Barrier",
                options=sorted(df["primary_barrier_category"].unique()),
            )
        with fc4:
            lang_filter = st.multiselect(
                "Preferred Language",
                options=sorted(df["preferred_language"].unique()),
            )

        fc5, fc6, fc7 = st.columns(3)
        with fc5:
            stage_filter = st.multiselect(
                "Current Stage",
                options=STAGE_ORDER,
            )
        with fc6:
            overdue_only = st.checkbox("Overdue follow-ups only", value=False)
        with fc7:
            sort_by = st.selectbox(
                "Sort by",
                ["Delay Risk Score ↓", "Days Since Finding ↓", "Missed Appointments ↓"],
            )

    # ── Filter logic ─────────────────────────────────────────────────────────
    filtered = df.copy()
    if tier_filter:
        filtered = filtered[filtered["delay_risk_tier"].isin(tier_filter)]
    if cancer_filter:
        filtered = filtered[filtered["suspected_cancer_type"].isin(cancer_filter)]
    if barrier_filter:
        filtered = filtered[filtered["primary_barrier_category"].isin(barrier_filter)]
    if lang_filter:
        filtered = filtered[filtered["preferred_language"].isin(lang_filter)]
    if stage_filter:
        filtered = filtered[filtered["current_stage"].isin(stage_filter)]
    if overdue_only:
        filtered = filtered[filtered["missed_appointments_last_90d"] > 0]

    sort_col_map = {
        "Delay Risk Score ↓": "delay_risk_score",
        "Days Since Finding ↓": "days_since_abnormal_result",
        "Missed Appointments ↓": "missed_appointments_last_90d",
    }
    filtered = filtered.sort_values(sort_col_map[sort_by], ascending=False)

    st.markdown(
        f'<div style="font-size:13px;color:#718096;margin-bottom:8px;">'
        f'Showing <strong>{len(filtered)}</strong> of <strong>{len(df)}</strong> patients</div>',
        unsafe_allow_html=True,
    )

    # ── Table ─────────────────────────────────────────────────────────────────
    display_cols = [
        "patient_id", "age", "suspected_cancer_type", "current_stage",
        "days_since_abnormal_result", "missed_appointments_last_90d",
        "delay_risk_score", "delay_risk_tier", "primary_barrier_category",
        "recommended_next_action", "navigator_priority", "preferred_language",
    ]
    display_df = filtered[display_cols].copy()
    display_df.columns = [
        "Patient ID", "Age", "Cancer Type", "Current Stage",
        "Days Since Finding", "Missed Appts (90d)",
        "Risk Score", "Risk Tier", "Primary Barrier",
        "Recommended Action", "Nav Priority", "Language",
    ]

    st.dataframe(
        display_df,
        use_container_width=True,
        height=440,
        column_config={
            "Risk Score": st.column_config.ProgressColumn(
                "Risk Score", min_value=0, max_value=1, format="%.2f"
            ),
            "Risk Tier": st.column_config.TextColumn("Risk Tier"),
            "Nav Priority": st.column_config.TextColumn("Priority"),
        },
        hide_index=True,
    )

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # ── Patient selector ─────────────────────────────────────────────────────
    st.markdown("#### Open Patient Detail")
    patient_options = filtered["patient_id"].tolist()
    if patient_options:
        selected = st.selectbox(
            "Select patient ID to view detail",
            options=patient_options,
            index=0,
            label_visibility="collapsed",
        )
        if st.button("→ Open Patient Detail", key="open_detail_btn"):
            st.session_state.selected_patient_id = selected
            st.info("✓ Patient selected. Navigate to **Patient Detail** to view full profile.")
    else:
        st.warning("No patients match the current filters.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — PATIENT DETAIL
# ══════════════════════════════════════════════════════════════════════════════

elif page_clean == "Patient Detail":
    disclaimer_banner()

    # Patient selector at top
    patient_options = df["patient_id"].tolist()
    col_sel, _ = st.columns([3, 5])
    with col_sel:
        sel_pid = st.selectbox(
            "Select Patient",
            options=patient_options,
            index=patient_options.index(st.session_state.selected_patient_id)
            if st.session_state.selected_patient_id in patient_options else 0,
            key="detail_selector",
        )
        st.session_state.selected_patient_id = sel_pid

    patient = df[df["patient_id"] == sel_pid].iloc[0].to_dict()
    tier = patient["delay_risk_tier"]
    score = patient["delay_risk_score"]
    tier_color = TIER_COLORS.get(tier, "#888")

    # ── Summary card ─────────────────────────────────────────────────────────
    st.markdown(
        f'<div style="background:#0C1B33;border-radius:12px;padding:20px 24px;margin:12px 0 16px 0;">'
        f'<div style="display:flex;justify-content:space-between;align-items:flex-start;">'
        f'<div>'
        f'<div style="font-size:13px;color:#8FBCCF;font-weight:500;letter-spacing:0.05em;">'
        f'SYNTHETIC PATIENT PROFILE</div>'
        f'<div style="font-size:22px;font-weight:700;color:white;margin-top:4px;">'
        f'{patient["patient_id"]}</div>'
        f'<div style="color:#8FBCCF;font-size:13px;margin-top:4px;">'
        f'{patient["age"]} yrs · {patient["sex"]} · {patient["preferred_language"]} · '
        f'{patient["insurance_type"]}</div>'
        f'<div style="color:#028090;font-size:14px;font-weight:600;margin-top:6px;">'
        f'Suspected: {patient["suspected_cancer_type"]} Cancer</div>'
        f'</div>'
        f'<div style="text-align:right;">'
        f'<div style="font-size:11px;color:#8FBCCF;margin-bottom:4px;">DELAY RISK</div>'
        f'<div style="font-size:40px;font-weight:700;color:{tier_color};">'
        f'{score:.2f}</div>'
        f'<div style="background:{tier_color};color:white;padding:3px 14px;'
        f'border-radius:20px;font-size:13px;font-weight:700;display:inline-block;">'
        f'{tier}</div>'
        f'</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── Stage timeline ────────────────────────────────────────────────────────
    st.markdown("**Current Stage in Care Journey**")
    st.markdown(stage_progress_html(patient["current_stage"]), unsafe_allow_html=True)
    st.markdown(
        f'<div style="font-size:12px;color:#718096;margin-top:6px;">'
        f'<strong>{patient["days_since_abnormal_result"]} days</strong> since abnormal finding detected</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔍 Risk & Barriers",
        "📋 Care Timeline",
        "💬 Navigator Notes",
        "🔄 Simulate Intervention",
    ])

    # ── Tab 1: Risk & Barriers ───────────────────────────────────────────────
    with tab1:
        col_r1, col_r2 = st.columns([1, 1])

        with col_r1:
            st.markdown("##### Top Risk Drivers")
            from data_generator import get_top_drivers
            drivers = get_top_drivers(patient)
            for label, contrib in drivers:
                pct = int(min(contrib / 0.25 * 100, 100))
                st.markdown(
                    f'<div style="margin-bottom:10px;">'
                    f'<div style="font-size:13px;color:#1e293b;margin-bottom:3px;">{label}</div>'
                    f'<div style="display:flex;align-items:center;gap:8px;">'
                    f'<div style="flex:1;background:#f1f5f9;border-radius:6px;height:8px;">'
                    f'<div style="width:{pct}%;background:{tier_color};border-radius:6px;height:8px;"></div>'
                    f'</div>'
                    f'<span style="font-size:12px;color:{tier_color};font-weight:600;">+{contrib:.3f}</span>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        with col_r2:
            st.markdown("##### Barrier Classification")
            primary = patient.get("primary_barrier_category", "—")
            secondary = patient.get("secondary_barrier_category", None)
            st.markdown(
                f'<div style="margin-bottom:12px;">'
                f'<div style="font-size:11px;color:#718096;font-weight:600;'
                f'letter-spacing:0.05em;margin-bottom:6px;">PRIMARY BARRIER</div>'
                f'{barrier_pill(primary, is_primary=True)}'
                f'</div>',
                unsafe_allow_html=True,
            )
            if secondary:
                st.markdown(
                    f'<div style="margin-bottom:16px;">'
                    f'<div style="font-size:11px;color:#718096;font-weight:600;'
                    f'letter-spacing:0.05em;margin-bottom:6px;">SECONDARY BARRIER</div>'
                    f'{barrier_pill(secondary, is_primary=False)}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            st.markdown("##### Profile Flags")
            flags = {
                "Transportation Risk": patient.get("transportation_risk_flag"),
                "Language Barrier": patient.get("language_barrier_flag"),
                "Insurance / Auth Delay": patient.get("insurance_delay_flag"),
                "Prior No-Show": patient.get("prior_no_show_flag"),
                "Portal Inactive": patient.get("portal_inactive_flag"),
                "Referral Incomplete": patient.get("referral_incomplete_flag"),
                "Care Fragmentation": patient.get("care_fragmentation_flag"),
                "Housing Instability": patient.get("housing_instability_flag"),
            }
            cols = st.columns(2)
            for j, (label, val) in enumerate(flags.items()):
                icon = "🔴" if val else "⚪"
                text_color = "#c0392b" if val else "#94a3b8"
                with cols[j % 2]:
                    st.markdown(
                        f'<div style="font-size:12px;color:{text_color};padding:2px 0;">'
                        f'{icon} {label}</div>',
                        unsafe_allow_html=True,
                    )

            st.markdown("##### Social Risk Profile")
            srs = patient.get("social_risk_score", 0)
            st.markdown(
                f'<div style="display:flex;align-items:center;gap:12px;margin-top:8px;">'
                f'<div style="font-size:28px;font-weight:700;color:#0C1B33;">{srs}</div>'
                f'<div style="font-size:12px;color:#718096;">/ 6<br>Social Risk Indicators Active</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # ── Tab 2: Care Timeline ─────────────────────────────────────────────────
    with tab2:
        st.markdown("##### Simulated Care Journey Timeline")
        st.markdown(
            '<div class="warning-box">This is a synthetic, illustrative timeline '
            'based on simulated patient data. Not derived from real EHR records.</div>',
            unsafe_allow_html=True,
        )

        stage_idx = patient.get("stage_index", 0)
        days = patient.get("days_since_abnormal_result", 0)

        timeline_events = [
            {"event": "Abnormal Finding Detected",   "day": 0,
             "status": "completed" if stage_idx >= 0 else "pending"},
            {"event": "Referral Ordered",            "day": 5,
             "status": "completed" if stage_idx >= 1 else ("overdue" if days > 14 else "pending")},
            {"event": "Specialist Consult Scheduled","day": patient.get("days_to_consult") or 18,
             "status": "completed" if stage_idx >= 3 else ("overdue" if stage_idx == 2 and days > 35 else "pending")},
            {"event": "Diagnostic Workup Ordered",   "day": (patient.get("days_to_consult") or 18) + 7,
             "status": "completed" if stage_idx >= 4 else "pending"},
            {"event": "Biopsy / Pathology Ordered",  "day": patient.get("days_to_biopsy") or 40,
             "status": "completed" if stage_idx >= 5 else ("overdue" if stage_idx == 4 and days > 50 else "pending")},
            {"event": "Pathology Results",           "day": patient.get("days_to_pathology") or 55,
             "status": "completed" if stage_idx >= 7 else ("pending" if stage_idx >= 6 else "not started")},
            {"event": "Treatment Planning",          "day": patient.get("days_to_treatment_plan") or 75,
             "status": "completed" if stage_idx >= 8 else ("in progress" if stage_idx == 7 else "not started")},
            {"event": "Treatment Start",             "day": patient.get("days_to_treatment_start") or 95,
             "status": "completed" if stage_idx >= 8 else "not started"},
        ]

        status_styles = {
            "completed":  ("#27ae60", "✓", "#f0fdf4", "#bbf7d0"),
            "overdue":    ("#c0392b", "⚠", "#fef2f2", "#fecaca"),
            "in progress":("#f39c12", "◉", "#fffbeb", "#fde68a"),
            "pending":    ("#028090", "○", "#f0f9ff", "#bae6fd"),
            "not started":("#94a3b8", "○", "#f8fafc", "#e2e8f0"),
        }

        for ev in timeline_events:
            st_key = ev["status"]
            col_, icn, bg, border = status_styles.get(st_key, status_styles["not started"])
            day_label = f"Day {ev['day']}" if ev["day"] is not None else "—"
            st.markdown(
                f'<div style="display:flex;align-items:center;gap:12px;'
                f'padding:10px 16px;margin-bottom:6px;background:{bg};'
                f'border:1px solid {border};border-radius:8px;">'
                f'<div style="font-size:18px;color:{col_};width:24px;text-align:center;">{icn}</div>'
                f'<div style="flex:1;">'
                f'<div style="font-size:13px;font-weight:600;color:#1e293b;">{ev["event"]}</div>'
                f'<div style="font-size:11px;color:#718096;">{day_label} · {st_key.title()}</div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            f'<div style="font-size:12px;color:#718096;margin-top:8px;">⏱ '
            f'Total elapsed time since finding: <strong>{days} days</strong></div>',
            unsafe_allow_html=True,
        )

    # ── Tab 3: Navigator Notes ───────────────────────────────────────────────
    with tab3:
        col_n1, col_n2 = st.columns([1, 1])

        with col_n1:
            st.markdown("##### Synthetic Navigator Note")
            note = generate_navigator_note(patient)
            st.markdown(
                f'<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;'
                f'padding:14px;font-size:12px;color:#334155;line-height:1.7;white-space:pre-wrap;">'
                f'{note}</div>',
                unsafe_allow_html=True,
            )

        with col_n2:
            st.markdown("##### Patient Communication Recommendation")
            comm = generate_patient_communication(patient)
            st.markdown(
                f'<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;'
                f'padding:14px;font-size:12px;color:#14532d;line-height:1.7;margin-bottom:12px;">'
                f'{comm["english_version"]}</div>',
                unsafe_allow_html=True,
            )
            if comm["language_note"]:
                st.markdown(
                    f'<div class="warning-box">{comm["language_note"]}</div>',
                    unsafe_allow_html=True,
                )

            st.markdown("##### Recommended Next Action")
            pkg = get_action_package(patient)
            st.markdown(
                f'<div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:8px;'
                f'padding:14px;">'
                f'<div style="font-size:13px;font-weight:700;color:#3730a3;margin-bottom:6px;">'
                f'{pkg["urgency"]}</div>'
                f'<div style="font-size:12px;color:#1e1b4b;line-height:1.6;">'
                + "<br>".join([f"• {a}" for a in pkg["primary_actions"]]) +
                f'</div></div>',
                unsafe_allow_html=True,
            )

    # ── Tab 4: Simulate Intervention ────────────────────────────────────────
    with tab4:
        st.markdown("##### Simulate Navigator Intervention")
        st.markdown(
            '<div class="info-box">Select a completed intervention to simulate how the '
            'patient\'s risk score might change. This is illustrative only — '
            'based on prototype model logic, not validated outcomes data.</div>',
            unsafe_allow_html=True,
        )

        intervention_type = st.selectbox(
            "Select completed intervention",
            options=[
                "Completed navigator outreach",
                "Referral escalated",
                "Transportation connected",
                "Insurance / auth resolved",
                "Interpreter arranged",
                "Social work connected",
                "Appointment rescheduled",
                "Care navigation assigned",
            ],
        )

        if st.button("▶ Run Simulation", key="run_sim"):
            result = simulate_intervention(patient, intervention_type)
            col_s1, col_s2, col_s3 = st.columns(3)
            with col_s1:
                st.metric("Original Score", f"{score:.3f}", label_visibility="visible")
            with col_s2:
                delta_str = f"-{result['delta']:.3f}"
                st.metric("New Score", f"{result['new_score']:.3f}", delta=delta_str, delta_color="inverse")
            with col_s3:
                st.metric("Risk Tier Change", result["new_tier"])

            st.markdown(
                f'<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;'
                f'padding:14px;margin-top:12px;">'
                f'<strong style="color:#14532d;">Simulation Result:</strong> '
                f'<span style="color:#166534;">'
                f'"{intervention_type}" reduced the simulated delay risk score by '
                f'<strong>{result["reduction_pct"]}%</strong> '
                f'({score:.3f} → {result["new_score"]:.3f}), '
                f'moving from <strong>{tier}</strong> to <strong>{result["new_tier"]}</strong>. '
                f'This is a prototype estimate only.</span>'
                f'</div>',
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — RECOMMENDATION ENGINE
# ══════════════════════════════════════════════════════════════════════════════

elif page_clean == "Recommendation Engine":
    disclaimer_banner()
    st.markdown(
        '<h2 style="font-size:24px;font-weight:700;color:#0C1B33;margin-bottom:4px;">'
        '⚡ Recommendation Engine</h2>'
        '<p style="color:#718096;font-size:14px;margin-bottom:16px;">'
        'Explore how the prototype maps patient risk profiles to recommended action packages.</p>',
        unsafe_allow_html=True,
    )

    col_sel2, _ = st.columns([3, 5])
    with col_sel2:
        patient_options2 = df["patient_id"].tolist()
        sel_pid2 = st.selectbox(
            "Select Patient",
            options=patient_options2,
            index=patient_options2.index(st.session_state.selected_patient_id)
            if st.session_state.selected_patient_id in patient_options2 else 0,
            key="rec_selector",
        )

    patient2 = df[df["patient_id"] == sel_pid2].iloc[0].to_dict()
    pkg2 = get_action_package(patient2)
    tier2 = patient2["delay_risk_tier"]
    tier_color2 = TIER_COLORS.get(tier2, "#888")

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    col_re1, col_re2 = st.columns([1, 1])

    with col_re1:
        st.markdown("#### Step 1 — Detected Risk Factors")
        from data_generator import get_top_drivers
        drivers2 = get_top_drivers(patient2)
        for label, contrib in drivers2:
            st.markdown(
                f'<div style="background:#fef2f2;border:1px solid #fecaca;'
                f'border-radius:6px;padding:8px 12px;margin-bottom:6px;">'
                f'<span style="font-size:13px;color:#991b1b;">⚠ {label}</span> '
                f'<span style="font-size:11px;color:#b91c1c;float:right;'
                f'font-weight:600;">weight: +{contrib:.3f}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown("#### Step 2 — Barrier Classification")
        st.markdown(
            f'<div style="background:#f0f9ff;border:1px solid #bae6fd;border-radius:8px;padding:14px;">'
            f'<div style="font-size:12px;color:#0369a1;font-weight:600;margin-bottom:6px;">'
            f'PRIMARY BARRIER IDENTIFIED</div>'
            f'<div style="font-size:15px;font-weight:700;color:#0C1B33;">'
            f'{pkg2["primary_barrier"]}</div>'
            f'{"<div style=\\'font-size:12px;color:#64748b;margin-top:6px;\\'>Secondary: " + pkg2["secondary_barrier"] + "</div>" if pkg2["secondary_barrier"] else ""}'
            f'<div style="font-size:12px;color:#475569;margin-top:10px;line-height:1.6;">'
            f'{pkg2["rationale"]}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col_re2:
        st.markdown("#### Step 3 — Action Package Generated")
        st.markdown(
            f'<div style="background:{tier_color2};color:white;border-radius:8px;'
            f'padding:10px 16px;margin-bottom:12px;">'
            f'<strong>{pkg2["urgency"]}</strong> | Channel: {pkg2["outreach_channel"]}'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.markdown("**Primary Actions:**")
        for action in pkg2["primary_actions"]:
            st.markdown(
                f'<div style="background:#f0fdf4;border:1px solid #bbf7d0;'
                f'border-radius:6px;padding:8px 12px;margin-bottom:6px;">'
                f'<span style="color:#14532d;font-size:13px;">✓ {action}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        if pkg2["secondary_actions"]:
            st.markdown("**Secondary Actions (from secondary barrier):**")
            for action in pkg2["secondary_actions"]:
                st.markdown(
                    f'<div style="background:#f8fafc;border:1px solid #e2e8f0;'
                    f'border-radius:6px;padding:8px 12px;margin-bottom:6px;">'
                    f'<span style="color:#475569;font-size:13px;">◦ {action}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # ── Action logic summary ─────────────────────────────────────────────────
    st.markdown("#### Complete Action Logic Map")
    st.markdown(
        '<p style="color:#718096;font-size:13px;">How each barrier category maps to an '
        'action package in the prototype engine.</p>',
        unsafe_allow_html=True,
    )
    from recommendations import ACTION_PACKAGES
    for barrier, pkg_info in ACTION_PACKAGES.items():
        with st.expander(f"  {barrier}  —  {pkg_info['urgency']}"):
            st.markdown(f"**Rationale:** {pkg_info['rationale']}")
            st.markdown(f"**Outreach channel:** {pkg_info['outreach_channel']}")
            st.markdown("**Actions:**")
            for act in pkg_info["actions"]:
                st.markdown(f"  • {act}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — EXECUTIVE IMPACT
# ══════════════════════════════════════════════════════════════════════════════

elif page_clean == "Executive Impact":
    disclaimer_banner()
    st.markdown(
        '<h2 style="font-size:24px;font-weight:700;color:#0C1B33;margin-bottom:4px;">'
        '📈 Executive Impact</h2>'
        '<p style="color:#718096;font-size:14px;margin-bottom:8px;">'
        'Simulated operational metrics illustrating potential impact. '
        '<em>All estimates are illustrative — based on synthetic data and prototype logic.</em></p>',
        unsafe_allow_html=True,
    )

    # ── Simulated impact KPIs ─────────────────────────────────────────────────
    total = len(df)
    high_crit = df[df["delay_risk_tier"].isin(["High", "Critical"])]
    n_high_crit = len(high_crit)
    avg_delay = df["days_since_abnormal_result"].mean()
    sim_prevented = int(n_high_crit * 0.62)
    sim_missed_reduction = int(df["missed_appointments_last_90d"].sum() * 0.35)
    sim_avg_days_saved = round(avg_delay * 0.28, 1)
    sim_nav_efficiency = 42
    sim_retention = int(n_high_crit * 0.18)

    st.markdown("#### Simulated Operational Impact — Prototype Estimates")
    st.markdown(
        '<div class="warning-box">All metrics below are simulated estimates based on '
        'synthetic patient data and prototype model logic. They are illustrative only '
        'and do not represent validated clinical or financial outcomes.</div>',
        unsafe_allow_html=True,
    )

    r1c1, r1c2, r1c3, r1c4 = st.columns(4)
    with r1c1:
        st.metric("High-Risk Patients Identified", f"{n_high_crit}", help="Patients flagged as High or Critical risk")
    with r1c2:
        st.metric("Est. Delays Preventable", f"{sim_prevented}", delta="~62% capture rate", delta_color="off")
    with r1c3:
        st.metric("Est. Missed Follow-Up Reduction", f"↓{sim_missed_reduction}", help="Simulated 35% reduction")
    with r1c4:
        st.metric("Est. Avg Days Saved", f"↓{sim_avg_days_saved}d", help="Simulated 28% reduction in average delay")

    r2c1, r2c2, r2c3, r2c4 = st.columns(4)
    with r2c1:
        st.metric("Navigator Efficiency Gain", f"↑{sim_nav_efficiency}%", help="Simulated prioritization uplift")
    with r2c2:
        st.metric("Est. Patient Retention Impact", f"+{sim_retention}", help="Patients remaining in system vs. leakage")
    with r2c3:
        st.metric("Cases Needing Escalation", f"{len(df[df['delay_risk_tier']=='Critical'])}")
    with r2c4:
        st.metric("Language-Barrier Patients", f"{df['language_barrier_flag'].sum()}", help="Requiring language support")

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    col_e1, col_e2 = st.columns([1, 1])

    with col_e1:
        st.markdown("#### Escalations by Barrier Type")
        crit_barriers = df[df["delay_risk_tier"] == "Critical"]["primary_barrier_category"].value_counts()
        fig_esc = go.Figure(go.Bar(
            x=crit_barriers.values.tolist(),
            y=crit_barriers.index.tolist(),
            orientation="h",
            marker_color="#c0392b",
            text=crit_barriers.values.tolist(),
            textposition="outside",
        ))
        fig_esc.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(l=0, r=30, t=10, b=0), height=280,
            xaxis=dict(title="Critical Cases", showgrid=True, gridcolor="#f0f0f0"),
            yaxis=dict(title=""), font=dict(family="Inter", size=11),
        )
        st.plotly_chart(fig_esc, use_container_width=True, config={"displayModeBar": False})

    with col_e2:
        st.markdown("#### Barrier Distribution — High + Critical Patients")
        hc_barriers = (
            df[df["delay_risk_tier"].isin(["High", "Critical"])]
            ["primary_barrier_category"].value_counts()
        )
        fig_pie = go.Figure(go.Pie(
            labels=hc_barriers.index.tolist(),
            values=hc_barriers.values.tolist(),
            hole=0.4,
            marker_colors=px.colors.qualitative.Set3[:len(hc_barriers)],
        ))
        fig_pie.update_layout(
            margin=dict(l=0, r=0, t=10, b=0), height=280,
            showlegend=True,
            legend=dict(orientation="v", font=dict(size=10)),
            font=dict(family="Inter", size=12),
        )
        st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})

    # ── Narrative ─────────────────────────────────────────────────────────────
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    st.markdown("#### Strategic Business Case")

    col_n1, col_n2, col_n3 = st.columns(3)
    narratives = [
        ("💰 Financial Value",
         "Hospitals benefit when fewer patients miss appointments, diagnostic and treatment "
         "delays are reduced, navigation resources are better targeted, and patients stay "
         "engaged within the system. Each prevented delay translates to reduced operational "
         "waste, fewer unused capacity slots, and improved patient throughput."),
        ("🏥 Quality & Experience",
         "Time-to-treatment is a key quality indicator in oncology. Proactive navigation "
         "reduces the burden on patients who already face significant stress. "
         "Better coordination improves satisfaction scores, reduces complaints, and "
         "strengthens the institution's reputation as a patient-centered cancer center."),
        ("📊 Strategic Positioning",
         "CAIA Navigator's federated architecture means the model improves with each "
         "participating institution. Over time, this creates a network advantage: better "
         "predictions, more equitable outcomes, and a reusable navigation infrastructure "
         "that extends to survivorship, trial matching, and toxicity monitoring."),
    ]
    for col, (title, body) in zip([col_n1, col_n2, col_n3], narratives):
        with col:
            st.markdown(
                f'<div style="background:#f8fafc;border:1px solid #e2e8f0;'
                f'border-radius:10px;padding:18px;height:100%;">'
                f'<div style="font-size:14px;font-weight:700;color:#0C1B33;margin-bottom:8px;">'
                f'{title}</div>'
                f'<div style="font-size:13px;color:#475569;line-height:1.7;">{body}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — MODEL & LOGIC
# ══════════════════════════════════════════════════════════════════════════════

elif page_clean == "Model & Logic":
    disclaimer_banner()
    st.markdown(
        '<h2 style="font-size:24px;font-weight:700;color:#0C1B33;margin-bottom:4px;">'
        '🧠 Model & Logic Explanation</h2>'
        '<p style="color:#718096;font-size:14px;margin-bottom:16px;">'
        'How the prototype risk engine works — explained for a non-technical audience.</p>',
        unsafe_allow_html=True,
    )

    explanation = get_model_explanation()

    # ── Overview ──────────────────────────────────────────────────────────────
    st.markdown("#### Approach")
    st.markdown(
        f'<div class="info-box">'
        f'<strong>{explanation["approach"]}</strong><br><br>'
        f'{explanation["description"]}'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # ── Factor table ──────────────────────────────────────────────────────────
    st.markdown("#### Risk Factors & Weights")
    st.markdown(
        '<p style="color:#718096;font-size:13px;">Each factor\'s explicit weight makes the '
        'model interpretable — navigators can understand exactly why a patient was flagged.</p>',
        unsafe_allow_html=True,
    )
    factors_df = pd.DataFrame(explanation["factors"])
    st.dataframe(
        factors_df.rename(columns={"factor": "Risk Factor", "weight": "Weight", "rationale": "Rationale"}),
        use_container_width=True,
        height=400,
        hide_index=True,
    )

    # ── Risk tiers ────────────────────────────────────────────────────────────
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    st.markdown("#### Risk Tier Definitions & Recommended Response")
    tier_cols = st.columns(4)
    tier_palette = {
        "Low":      ("#27ae60", "#f0fdf4", "#bbf7d0"),
        "Moderate": ("#f39c12", "#fffbeb", "#fde68a"),
        "High":     ("#e67e22", "#fff7ed", "#fed7aa"),
        "Critical": ("#c0392b", "#fef2f2", "#fecaca"),
    }
    for col, tier_info in zip(tier_cols, explanation["tiers"]):
        t = tier_info["tier"]
        c, bg, border = tier_palette.get(t, ("#888", "#f8f8f8", "#ddd"))
        with col:
            st.markdown(
                f'<div style="background:{bg};border:1.5px solid {border};'
                f'border-radius:10px;padding:16px;text-align:center;">'
                f'<div style="font-size:18px;font-weight:700;color:{c};">{t}</div>'
                f'<div style="font-size:13px;color:#64748b;margin:4px 0 8px 0;">'
                f'{tier_info["range"]}</div>'
                f'<div style="font-size:12px;color:{c};font-weight:600;">'
                f'{tier_info["action"]}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # ── Data generation ───────────────────────────────────────────────────────
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    st.markdown("#### Synthetic Data Generation")
    st.markdown(
        '<div class="info-box">'
        'All patient data is generated programmatically using Python\'s NumPy and random libraries '
        'with a fixed random seed for reproducibility. The dataset includes 250 synthetic patient '
        'profiles with realistic distributions of cancer types, barrier combinations, delay severity, '
        'demographics, and operational stage. No real patient data is used at any point. '
        'The generator creates correlated flag patterns (e.g., language barrier more likely with '
        'non-English preference; insurance delay more likely with Medicaid/uninsured) to '
        'produce a believable prototype dataset.'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── Federated learning ────────────────────────────────────────────────────
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    st.markdown("#### Federated Learning & CAIA Context")

    col_f1, col_f2 = st.columns([3, 2])

    with col_f1:
        st.markdown(
            f'<div class="info-box">{explanation["federated_context"]}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("")
        federated_steps = [
            ("🏥 Hospital A", "Trains locally on de-identified EHR data",        "#e0f2fe"),
            ("🏥 Hospital B", "Trains locally on de-identified EHR data",        "#e0f2fe"),
            ("🏥 Hospital C", "Trains locally on de-identified EHR data",        "#e0f2fe"),
            ("🔗 CAIA Hub",   "Aggregates model parameters only — no raw data",  "#f0fdf4"),
            ("📡 Shared Model","Improved, generalized model distributed back",   "#fef9c3"),
        ]
        for icon_label, desc, bg in federated_steps:
            st.markdown(
                f'<div style="background:{bg};border-radius:6px;padding:8px 12px;'
                f'margin-bottom:6px;display:flex;align-items:center;gap:10px;">'
                f'<strong style="font-size:13px;color:#0C1B33;min-width:130px;">{icon_label}</strong>'
                f'<span style="font-size:12px;color:#475569;">{desc}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

    with col_f2:
        st.markdown("##### Future Roadmap")
        roadmap = [
            "Validate on real de-identified operational oncology data",
            "Incorporate federated learning across CAIA hospital sites",
            "Calibrate by institution and patient population",
            "Conduct workflow testing with nurse navigators",
            "Evaluate fairness across race, language, insurance subgroups",
            "Test intervention impact prospectively",
            "Compare local vs. multi-site model performance",
            "Refine recommendation logic with clinical stakeholders",
            "Extend to survivorship and toxicity monitoring",
            "Integrate trial matching eligibility layer",
        ]
        for i, step in enumerate(roadmap):
            st.markdown(
                f'<div style="display:flex;gap:10px;padding:6px 0;'
                f'border-bottom:1px solid #f1f5f9;">'
                f'<span style="background:#028090;color:white;border-radius:50%;'
                f'min-width:20px;height:20px;display:flex;align-items:center;'
                f'justify-content:center;font-size:10px;font-weight:700;">{i+1}</span>'
                f'<span style="font-size:12px;color:#334155;line-height:1.5;">{step}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
