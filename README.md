# 🧭 CAIA Navigator
### AI-Powered Cancer Navigation & Delay Prevention
**Proof of Concept Demo — Synthetic Data Only — Not for Clinical Use**

---

> *"Helping care teams identify patients at risk of delay and trigger the right support
> before missed follow-up becomes missed survival."*

---

## ⚠️ Disclaimer

**This is a proof of concept prototype built for a case competition.**
All patient data is entirely synthetic and programmatically generated.
No real patient data is used at any point.
All risk scores, predictions, and recommendations are simulated prototype logic.
This application is **not validated for clinical use** and **must not be used for
clinical decision making** under any circumstances.

---

## Overview

CAIA Navigator is a prototype cancer care navigation dashboard designed to demonstrate
how an AI-powered platform could help hospital care navigators identify patients at
elevated risk of delay between suspicious finding, diagnosis, and treatment start.

Built for the **Johns Hopkins JHGCC × AIC Cancer AI Alliance Case Competition**.

The system demonstrates:
- Proactive patient identification before delays occur
- Barrier-aware next-best-action recommendations
- Human-in-the-loop navigation support
- Operational and executive-level impact metrics

---

## Features

| Page | Description |
|------|-------------|
| 📊 Overview Dashboard | KPI cards, risk distribution, barrier analysis, delay trends |
| 👥 Patient Queue | Filterable, sortable patient table with priority ranking |
| 🔍 Patient Detail | Individual profile, care timeline, risk drivers, navigator notes |
| ⚡ Recommendation Engine | Action package logic and explainability |
| 📈 Executive Impact | Simulated operational metrics and business case |
| 🧠 Model & Logic | Transparent explanation of risk model and federated learning context |

---

## Tech Stack

- **Python 3.9+**
- **Streamlit** — UI framework
- **Pandas / NumPy** — Data generation and processing
- **Plotly** — Interactive visualizations

---

## How to Run Locally

### 1. Clone / download the project

```bash
git clone <repo-url>
cd caia_navigator
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## File Structure

```
caia_navigator/
├── app.py               # Main Streamlit application (all pages)
├── data_generator.py    # Synthetic patient dataset generation
├── model_logic.py       # Risk scoring and intervention simulation
├── recommendations.py   # Action package engine and navigator notes
├── utils.py             # Shared UI utilities and styling helpers
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

---

## Synthetic Data

The prototype generates 250 synthetic patient profiles at startup with:
- 7 cancer types with realistic prevalence weights
- 9 care journey stages
- 12 operational and social risk factors
- 9 barrier categories
- Correlated flag patterns (e.g., language barriers more likely for non-English speakers)
- Realistic delay timing distributions

All data is re-generated from a fixed random seed on each fresh session.

---

## Risk Model

The prototype uses a **transparent weighted additive scoring model**:

- 12 explicit risk factors with assigned weights (sum to ~1.0)
- Scores mapped to 4 tiers: Low / Moderate / High / Critical
- Top drivers identified and displayed for each patient
- Intervention simulation shows estimated score reduction

This approach was chosen for **explainability** — navigators can see exactly why
a patient was flagged without needing to interpret a black-box ML model.

---

## Future Improvements

1. Validate on real de-identified operational oncology data
2. Incorporate federated learning across CAIA hospital sites
3. Calibrate by institution and patient population
4. Conduct workflow testing with oncology nurse navigators
5. Evaluate fairness across race, language, payer, and age subgroups
6. Test intervention impact prospectively with control group
7. Compare local vs. multi-site model performance
8. Refine recommendation logic with clinical and operational stakeholders
9. Extend to survivorship monitoring and toxicity flagging
10. Add trial matching eligibility identification layer

---

## Architecture Note

```
data_generator.py  →  generates synthetic DataFrame
        ↓
model_logic.py     →  scores each patient, simulates interventions
        ↓
recommendations.py →  maps risk profiles to action packages
        ↓
utils.py           →  shared styling, badge rendering, HTML helpers
        ↓
app.py             →  Streamlit UI, all 6 pages, session state
```

---

*JHGCC × AIC · Johns Hopkins Carey Business School · Cancer AI Alliance Challenge · 2025*
