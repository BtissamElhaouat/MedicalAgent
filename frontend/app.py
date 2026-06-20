"""
Frontend Streamlit — Système Multi-Agents Médical
=================================================

Design premium blanc médical — style Apple Health
4 écrans : Intake | Consultation | Physician | Report
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime

# ── Configuration de la page ─────────────────────────────────────────────────
st.set_page_config(
    page_title="MedAgent — Plateforme de Consultation Clinique",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Configuration API ─────────────────────────────────────────────────────────
BACKEND_URL = "http://localhost:8000"

# ── CSS Premium Blanc Médical ─────────────────────────────────────────────────
st.markdown("""
<style>
/* ═══ Google Fonts ═══ */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');

/* ═══ Variables globales ═══ */
:root {
    --primary: #0071e3;
    --primary-light: #3a8ef0;
    --primary-dark: #0051a2;
    --teal: #00b69b;
    --teal-light: #00d4b4;
    --purple: #7c3aed;
    --orange: #f59e0b;
    --danger: #ef4444;
    --success: #10b981;

    --bg: #f5f7fa;
    --bg-white: #ffffff;
    --bg-subtle: #eef2f7;
    --sidebar-bg: #ffffff;

    --text-dark: #0f172a;
    --text-mid: #334155;
    --text-soft: #64748b;
    --text-muted: #94a3b8;

    --border: #e2e8f0;
    --border-focus: #0071e3;

    --shadow-sm: 0 1px 3px rgba(15,23,42,0.06), 0 1px 2px rgba(15,23,42,0.04);
    --shadow-md: 0 4px 16px rgba(15,23,42,0.08), 0 2px 6px rgba(15,23,42,0.04);
    --shadow-lg: 0 12px 40px rgba(15,23,42,0.10), 0 4px 12px rgba(15,23,42,0.06);
    --shadow-blue: 0 8px 30px rgba(0,113,227,0.18);
    --shadow-teal: 0 8px 30px rgba(0,182,155,0.18);

    --radius-sm: 10px;
    --radius-md: 16px;
    --radius-lg: 24px;
    --radius-xl: 32px;
}

/* ═══ Reset & Base ═══ */
*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stApp"] {
    background-color: var(--bg) !important;
    color: var(--text-dark) !important;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
}

[data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
}

[data-testid="stMain"] {
    background: var(--bg) !important;
}

/* ═══ Sidebar ═══ */
[data-testid="stSidebar"] {
    background: var(--sidebar-bg) !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 4px 0 20px rgba(15,23,42,0.04) !important;
}

[data-testid="stSidebar"] > div {
    padding: 0 !important;
}

/* ═══ Sidebar Brand ═══ */
.sidebar-brand {
    padding: 2rem 1.5rem 1.5rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 0.5rem;
}

.brand-logo {
    width: 52px;
    height: 52px;
    background: linear-gradient(135deg, #0071e3, #00b69b);
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.6rem;
    margin-bottom: 0.75rem;
    box-shadow: var(--shadow-blue);
}

.brand-name {
    font-size: 1.3rem !important;
    font-weight: 800 !important;
    color: var(--text-dark) !important;
    letter-spacing: -0.03em;
    margin: 0 !important;
}

.brand-sub {
    font-size: 0.75rem !important;
    color: var(--text-muted) !important;
    margin: 0.2rem 0 0 !important;
    font-weight: 400 !important;
}

/* ═══ Nav Steps Sidebar ═══ */
.nav-section {
    padding: 1rem 1rem;
}

.nav-label {
    font-size: 0.65rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: var(--text-muted) !important;
    padding: 0 0.5rem;
    margin-bottom: 0.5rem !important;
}

.nav-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.7rem 0.9rem;
    border-radius: var(--radius-sm);
    margin-bottom: 0.25rem;
    cursor: default;
    transition: all 0.2s ease;
}

.nav-item.active {
    background: linear-gradient(135deg, rgba(0,113,227,0.1), rgba(0,182,155,0.08));
    border: 1px solid rgba(0,113,227,0.15);
}

.nav-item.inactive {
    opacity: 0.5;
}

.nav-step-num {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.7rem;
    font-weight: 700;
    flex-shrink: 0;
}

.nav-step-num.active {
    background: linear-gradient(135deg, #0071e3, #00b69b);
    color: white;
    box-shadow: var(--shadow-blue);
}

.nav-step-num.inactive {
    background: var(--bg-subtle);
    color: var(--text-muted);
}

.nav-item-text-title {
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    color: var(--text-dark) !important;
    line-height: 1.2 !important;
}

.nav-item-text-sub {
    font-size: 0.68rem !important;
    color: var(--text-muted) !important;
    line-height: 1.2 !important;
}

/* ═══ Sidebar info pill ═══ */
.info-pill {
    background: var(--bg-subtle);
    border-radius: var(--radius-sm);
    padding: 0.9rem 1rem;
    margin: 0.5rem 1rem;
    font-size: 0.8rem;
    color: var(--text-soft);
    line-height: 1.6;
}

.info-pill strong {
    color: var(--text-dark) !important;
    font-weight: 600 !important;
}

.status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 6px;
}

.status-dot.green { background: #10b981; box-shadow: 0 0 6px rgba(16,185,129,0.5); }
.status-dot.red { background: #ef4444; }
.status-dot.blue { background: #0071e3; box-shadow: 0 0 6px rgba(0,113,227,0.5); }
.status-dot.orange { background: #f59e0b; }
.status-dot.purple { background: #7c3aed; }

/* ═══ Page header ═══ */
.page-header {
    padding: 2.5rem 0 1.5rem;
    margin-bottom: 1.5rem;
}

.page-header-eyebrow {
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    color: var(--primary) !important;
    margin-bottom: 0.4rem !important;
}

.page-header h1 {
    font-size: 2rem !important;
    font-weight: 800 !important;
    color: var(--text-dark) !important;
    letter-spacing: -0.04em !important;
    line-height: 1.15 !important;
    margin: 0 0 0.4rem !important;
}

.page-header p {
    font-size: 0.95rem !important;
    color: var(--text-soft) !important;
    margin: 0 !important;
    line-height: 1.5 !important;
}

/* ═══ Hero card (page d'accueil) ═══ */
.hero-card {
    background: linear-gradient(135deg, #0071e3 0%, #00b69b 100%);
    border-radius: var(--radius-xl);
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-blue);
}

.hero-card::before {
    content: '';
    position: absolute;
    top: -60px;
    right: -60px;
    width: 280px;
    height: 280px;
    background: rgba(255,255,255,0.08);
    border-radius: 50%;
}

.hero-card::after {
    content: '';
    position: absolute;
    bottom: -80px;
    left: 40%;
    width: 200px;
    height: 200px;
    background: rgba(255,255,255,0.05);
    border-radius: 50%;
}

.hero-card h1 {
    font-size: 1.8rem !important;
    font-weight: 800 !important;
    color: white !important;
    letter-spacing: -0.04em !important;
    margin: 0 0 0.4rem !important;
}

.hero-card p {
    color: rgba(255,255,255,0.82) !important;
    font-size: 0.92rem !important;
    margin: 0 !important;
}

/* ═══ Cards ═══ */
.card {
    background: var(--bg-white);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.5rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--shadow-sm);
    transition: box-shadow 0.2s ease, transform 0.2s ease;
}

.card:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-1px);
}

.card-title {
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    color: var(--text-muted) !important;
    margin-bottom: 1rem !important;
}

.card-heading {
    font-size: 1rem !important;
    font-weight: 700 !important;
    color: var(--text-dark) !important;
    margin-bottom: 0.75rem !important;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ═══ Disclaimer ═══ */
.disclaimer {
    background: #fff7ed;
    border: 1px solid #fed7aa;
    border-left: 3px solid #f59e0b;
    border-radius: var(--radius-sm);
    padding: 0.9rem 1.2rem;
    margin-bottom: 1.25rem;
    font-size: 0.82rem;
    color: #92400e;
    line-height: 1.5;
}

/* ═══ Step indicators ═══ */
.step-chips {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-bottom: 1.5rem;
}

.step-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.35rem 0.85rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    border: 1.5px solid var(--border);
    background: var(--bg-white);
    color: var(--text-muted);
    transition: all 0.2s ease;
}

.step-chip.active {
    background: var(--primary);
    border-color: var(--primary);
    color: white;
    box-shadow: var(--shadow-blue);
}

.step-chip.done {
    background: #ecfdf5;
    border-color: #6ee7b7;
    color: #065f46;
}

/* ═══ Question card ═══ */
.question-card {
    background: linear-gradient(135deg, #eff6ff, #f0fdf4);
    border: 1.5px solid #bfdbfe;
    border-radius: var(--radius-md);
    padding: 1.75rem;
    margin-bottom: 1.25rem;
    position: relative;
    overflow: hidden;
    animation: fadeSlide 0.4s ease-out;
}

.question-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #0071e3, #00b69b);
    border-radius: 3px 3px 0 0;
}

@keyframes fadeSlide {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

.question-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--primary);
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}

.question-text {
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--text-dark);
    line-height: 1.55;
}

/* ═══ Progress ═══ */
.progress-wrap {
    background: var(--bg-white);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.25rem 1.5rem;
    margin-bottom: 1.25rem;
}

.progress-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
}

.progress-label {
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--text-soft);
}

.progress-pct {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--primary);
}

.progress-track {
    background: var(--bg-subtle);
    border-radius: 999px;
    height: 8px;
    overflow: hidden;
}

.progress-bar {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #0071e3, #00b69b);
    transition: width 0.6s cubic-bezier(0.4,0,0.2,1);
    box-shadow: 0 0 8px rgba(0,113,227,0.35);
}

/* ═══ Q&A items ═══ */
.qa-item {
    border-left: 3px solid var(--border);
    padding: 0.7rem 0 0.7rem 1rem;
    margin-bottom: 0.75rem;
    transition: border-color 0.2s;
}

.qa-item:hover { border-left-color: var(--primary); }

.qa-q {
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--primary);
    margin-bottom: 0.3rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.qa-a {
    font-size: 0.88rem;
    color: var(--text-mid);
    line-height: 1.5;
}

/* ═══ Metric chips ═══ */
.metric-chip {
    background: var(--bg-white);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.2rem 1.25rem;
    text-align: center;
    box-shadow: var(--shadow-sm);
}

.metric-chip-value {
    font-size: 1.5rem;
    font-weight: 800;
    color: var(--text-dark);
    letter-spacing: -0.04em;
    line-height: 1.1;
}

.metric-chip-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin-top: 0.25rem;
}

/* ═══ Report paper style ═══ */
.report-paper {
    background: #ffffff !important;
    color: #1e293b !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: var(--radius-md) !important;
    padding: 2.5rem 3.5rem !important;
    max-height: 75vh;
    overflow-y: auto;
    box-shadow: var(--shadow-lg) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    line-height: 1.7 !important;
}

.report-paper h1 {
    font-size: 1.75rem !important;
    font-weight: 800 !important;
    color: #0f172a !important;
    border-bottom: 2px solid #e2e8f0 !important;
    padding-bottom: 0.8rem !important;
    margin-bottom: 1.5rem !important;
    margin-top: 0.5rem !important;
    text-align: center !important;
}

.report-paper h2 {
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    color: #1e293b !important;
    margin-top: 1.8rem !important;
    margin-bottom: 0.8rem !important;
    border-left: 4px solid var(--primary) !important;
    padding-left: 0.6rem !important;
}

.report-paper p {
    font-size: 0.9rem !important;
    color: #334155 !important;
    margin-bottom: 0.8rem !important;
}

.report-paper strong {
    color: #0f172a !important;
}

.report-paper code {
    background-color: #f1f5f9 !important;
    color: #0f172a !important;
    padding: 0.15rem 0.35rem !important;
    border-radius: 4px !important;
    font-size: 0.85em !important;
}

.report-paper hr {
    border: 0 !important;
    border-top: 1px solid #cbd5e1 !important;
    margin: 1.75rem 0 !important;
}

.report-paper ul {
    margin-bottom: 0.8rem !important;
    padding-left: 1.5rem !important;
}

.report-paper li {
    font-size: 0.9rem !important;
    color: #334155 !important;
    margin-bottom: 0.35rem !important;
}

/* ═══ Workflow steps (info card) ═══ */
.workflow-step {
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
    padding: 0.85rem 0;
    border-bottom: 1px solid var(--border);
}

.workflow-step:last-child { border-bottom: none; }

.workflow-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
}

.workflow-icon.blue  { background: #eff6ff; }
.workflow-icon.teal  { background: #f0fdf4; }
.workflow-icon.purple{ background: #f5f3ff; }
.workflow-icon.green { background: #ecfdf5; }

.workflow-title {
    font-size: 0.85rem;
    font-weight: 700;
    color: var(--text-dark);
    line-height: 1.2;
}

.workflow-desc {
    font-size: 0.75rem;
    color: var(--text-soft);
    margin-top: 0.15rem;
}

/* ═══ Tech badge ═══ */
.tech-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.3rem 0.7rem;
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-soft);
    margin: 0.2rem;
}

/* ═══ Demo case card ═══ */
.demo-case {
    background: var(--bg-subtle);
    border: 1.5px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 0.85rem 1rem;
    margin-bottom: 0.5rem;
    cursor: pointer;
    transition: all 0.2s ease;
}

.demo-case:hover {
    border-color: var(--primary);
    background: #eff6ff;
    transform: translateX(3px);
}

.demo-case-name {
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--text-dark);
}

.demo-case-desc {
    font-size: 0.73rem;
    color: var(--text-soft);
    margin-top: 0.2rem;
    line-height: 1.4;
}

/* ═══ API status badge ═══ */
.api-badge {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.65rem 1rem;
    border-radius: var(--radius-sm);
    font-size: 0.78rem;
    font-weight: 600;
    margin: 0.5rem 1rem;
}

.api-badge.ok {
    background: #ecfdf5;
    border: 1px solid #6ee7b7;
    color: #065f46;
}

.api-badge.fail {
    background: #fff1f2;
    border: 1px solid #fecaca;
    color: #991b1b;
}

/* ═══ Streamlit overrides ═══ */
.stButton > button {
    background: linear-gradient(135deg, #0071e3, #00b69b) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-sm) !important;
    padding: 0.6rem 1.4rem !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    letter-spacing: -0.01em !important;
    transition: all 0.25s cubic-bezier(0.4,0,0.2,1) !important;
    box-shadow: 0 2px 10px rgba(0,113,227,0.2) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(0,113,227,0.35) !important;
}

.stButton > button:active {
    transform: translateY(0) !important;
}

.stButton > button[disabled] {
    background: var(--bg-subtle) !important;
    color: var(--text-muted) !important;
    box-shadow: none !important;
    transform: none !important;
}

/* Download button */
.stDownloadButton > button {
    background: white !important;
    color: var(--primary) !important;
    border: 1.5px solid var(--primary) !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    transition: all 0.2s ease !important;
}

.stDownloadButton > button:hover {
    background: var(--primary) !important;
    color: white !important;
}

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    background: var(--bg-white) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-dark) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 0.88rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
    box-shadow: var(--shadow-sm) !important;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px rgba(0,113,227,0.12) !important;
}

.stSelectbox > div > div {
    background: var(--bg-white) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-dark) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* Labels */
.stTextInput label, .stTextArea label, .stSelectbox label,
.stNumberInput label {
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    color: var(--text-mid) !important;
    margin-bottom: 0.35rem !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

/* Expander */
.streamlit-expanderHeader {
    background: var(--bg-white) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 600 !important;
    color: var(--text-dark) !important;
    font-size: 0.88rem !important;
}

/* Metrics */
[data-testid="metric-container"] {
    background: var(--bg-white) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-md) !important;
    padding: 1rem 1.2rem !important;
    box-shadow: var(--shadow-sm) !important;
}

[data-testid="stMetricValue"] {
    color: var(--text-dark) !important;
    font-weight: 800 !important;
    letter-spacing: -0.04em !important;
}

[data-testid="stMetricLabel"] {
    color: var(--text-muted) !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}

/* Spinner */
.stSpinner > div {
    border-top-color: var(--primary) !important;
}

/* Alerts */
.stAlert {
    border-radius: var(--radius-sm) !important;
    font-size: 0.85rem !important;
}

/* Divider */
.divider {
    height: 1px;
    background: var(--border);
    margin: 1.25rem 0;
}

/* Scrollbar */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

/* Section divider with label */
.section-label {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin: 1.25rem 0 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

/* Physician screen header */
.screen-header-purple {
    background: linear-gradient(135deg, #7c3aed 0%, #0071e3 100%);
    border-radius: var(--radius-xl);
    padding: 2rem 2.5rem;
    margin-bottom: 1.75rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 30px rgba(124,58,237,0.2);
}

.screen-header-purple::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 200px; height: 200px;
    background: rgba(255,255,255,0.06);
    border-radius: 50%;
}

.screen-header-purple h1,
.screen-header-green h1 {
    font-size: 1.7rem !important;
    font-weight: 800 !important;
    color: white !important;
    letter-spacing: -0.04em !important;
    margin: 0 0 0.3rem !important;
}

.screen-header-purple p,
.screen-header-green p {
    color: rgba(255,255,255,0.8) !important;
    font-size: 0.88rem !important;
    margin: 0 !important;
}

.screen-header-green {
    background: linear-gradient(135deg, #059669 0%, #0071e3 100%);
    border-radius: var(--radius-xl);
    padding: 2rem 2.5rem;
    margin-bottom: 1.75rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 30px rgba(5,150,105,0.2);
}

.screen-header-green::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 200px; height: 200px;
    background: rgba(255,255,255,0.06);
    border-radius: 50%;
}

/* Clinical form fields */
.field-label {
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--text-mid);
    margin-bottom: 0.4rem;
    display: block;
}

/* Disclaimer box physician */
.disclaimer-blue {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 3px solid var(--primary);
    border-radius: var(--radius-sm);
    padding: 0.9rem 1.2rem;
    font-size: 0.8rem;
    color: #1e40af;
    line-height: 1.55;
    margin: 0.75rem 0;
}

/* Reset button variant */
.stButton > button.reset-btn {
    background: white !important;
    color: var(--text-soft) !important;
    border: 1.5px solid var(--border) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* Full-width sidebar button */
[data-testid="stSidebar"] .stButton > button {
    background: var(--bg-subtle) !important;
    color: var(--text-mid) !important;
    border: 1px solid var(--border) !important;
    box-shadow: none !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: #fff1f2 !important;
    border-color: #fca5a5 !important;
    color: #dc2626 !important;
    transform: none !important;
    box-shadow: none !important;
}

</style>
""", unsafe_allow_html=True)


# ── Client API ────────────────────────────────────────────────────────────────

class APIClient:
    """Client HTTP pour communiquer avec le backend FastAPI."""

    def __init__(self, base_url: str):
        self.base_url = base_url

    def start_session(self) -> dict:
        r = requests.post(f"{self.base_url}/sessions/start", timeout=10)
        r.raise_for_status()
        return r.json()

    def start_consultation(self, thread_id: str, patient_info: dict) -> dict:
        payload = {
            "thread_id": thread_id,
            "patient_info": patient_info
        }
        r = requests.post(f"{self.base_url}/consultation/start", json=payload, timeout=600)
        r.raise_for_status()
        return r.json()

    def resume_consultation(self, thread_id: str, resume_value) -> dict:
        payload = {
            "thread_id": thread_id,
            "resume_value": resume_value
        }
        r = requests.post(f"{self.base_url}/consultation/resume", json=payload, timeout=600)
        r.raise_for_status()
        return r.json()

    def get_state(self, thread_id: str) -> dict:
        r = requests.get(f"{self.base_url}/consultation/{thread_id}", timeout=10)
        r.raise_for_status()
        return r.json()

    def get_report(self, thread_id: str) -> dict:
        r = requests.get(f"{self.base_url}/consultation/{thread_id}/report", timeout=10)
        r.raise_for_status()
        return r.json()

    def health_check(self) -> bool:
        try:
            r = requests.get(f"{self.base_url}/health", timeout=5)
            return r.status_code == 200 and r.json().get("graph_initialized", False)
        except Exception:
            return False


api = APIClient(BACKEND_URL)


# ── Session State Init ────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "page": "intake",
        "thread_id": None,
        "patient_info": {},
        "current_interrupt": None,
        "current_status": None,
        "state": {},
        "error": None,
        "consultation_history": [],
        "api_available": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session()


# ── Sidebar ───────────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        # Brand
        st.markdown("""
        <div class='sidebar-brand'>
            <div class='brand-logo'>🏥</div>
            <div class='brand-name'>MedAgent</div>
            <div class='brand-sub'>Plateforme Clinique · v1.0</div>
        </div>
        """, unsafe_allow_html=True)

        # Navigation
        steps = [
            ("intake",        "1", "📋", "Saisie Patient",   "Informations cliniques"),
            ("consultation",  "2", "💬", "Consultation",      "Q&A diagnostique"),
            ("physician",     "3", "👨‍⚕️", "Revue Médecin",   "Human-in-the-Loop"),
            ("report",        "4", "📊", "Rapport Final",     "Synthèse structurée"),
        ]

        st.markdown("<div class='nav-section'><div class='nav-label'>Navigation</div>", unsafe_allow_html=True)
        for page_id, num, icon, label, sublabel in steps:
            is_current = st.session_state.page == page_id
            cls_item = "active" if is_current else "inactive"
            cls_num  = "active" if is_current else "inactive"
            st.markdown(
                f"<div class='nav-item {cls_item}'>"
                f"  <div class='nav-step-num {cls_num}'>{num}</div>"
                f"  <div>"
                f"    <div class='nav-item-text-title'>{icon} {label}</div>"
                f"    <div class='nav-item-text-sub'>{sublabel}</div>"
                f"  </div>"
                f"</div>",
                unsafe_allow_html=True
            )
        st.markdown("</div>", unsafe_allow_html=True)

        # Session info
        if st.session_state.thread_id or st.session_state.patient_info:
            info_parts = []
            if st.session_state.patient_info:
                pi = st.session_state.patient_info
                info_parts.append(f"<strong>{pi.get('name', '—')}</strong>")
                info_parts.append(f"{pi.get('age', '—')} ans · {pi.get('gender', '—')}")
            if st.session_state.thread_id:
                short = st.session_state.thread_id[:8] + "…"
                info_parts.append(f"Session <code>{short}</code>")
            if st.session_state.current_status:
                status_map = {
                    "awaiting_patient":   ("blue",   "En attente réponse"),
                    "awaiting_physician": ("purple", "Revue médecin"),
                    "complete":           ("green",  "Terminé"),
                    "questioning":        ("blue",   "Questions en cours"),
                    "running":            ("blue",   "En cours"),
                }
                dot_cls, lbl = status_map.get(
                    st.session_state.current_status,
                    ("blue", st.session_state.current_status)
                )
                info_parts.append(
                    f"<span class='status-dot {dot_cls}'></span>{lbl}"
                )

            st.markdown(
                "<div class='info-pill'>" + "<br>".join(info_parts) + "</div>",
                unsafe_allow_html=True
            )

        # API status
        api_ok = api.health_check()
        st.session_state.api_available = api_ok
        if api_ok:
            st.markdown(
                "<div class='api-badge ok'>✅ Backend connecté</div>",
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                "<div class='api-badge fail'>❌ Backend hors ligne<br>"
                "<span style='font-weight:400;font-size:0.72rem'>uvicorn app.api:app --reload</span></div>",
                unsafe_allow_html=True
            )

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        # Reset
        if st.button("🔄 Nouvelle Consultation", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()




# ══════════════════════════════════════════════════════════════════════════════
# ÉCRAN 1 — SAISIE DU CAS PATIENT
# ══════════════════════════════════════════════════════════════════════════════
def render_intake():
    # Hero
    st.markdown("""
    <div class='hero-card'>
        <h1>🏥 Plateforme de Consultation Clinique</h1>
        <p>Orientation et Suivi Clinique</p>
    </div>
    """, unsafe_allow_html=True)



    if not st.session_state.api_available:
        st.error(
            "❌ **Backend non disponible.** "
            "Démarrez le serveur : `uvicorn app.api:app --reload` dans le dossier `backend/`"
        )

    col_form, col_info = st.columns([3, 2], gap="large")

    with col_form:
        st.markdown("""
        <div class='card'>
            <div class='card-title'>📋 Dossier Patient</div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            patient_name = st.text_input(
                "Nom complet *",
                placeholder="Jean Dupont",
                value=st.session_state.get("def_name", ""),
            )
            patient_age = st.number_input(
                "Âge (années) *",
                min_value=0, max_value=150,
                value=st.session_state.get("def_age", 35),
            )
        with col2:
            options_g = ["Masculin", "Féminin", "Autre / Non précisé"]
            def_gender = st.session_state.get("def_gender", "Masculin")
            idx_g = options_g.index(def_gender) if def_gender in options_g else 0
            patient_gender = st.selectbox("Genre *", options=options_g, index=idx_g)
            gender_map = {"Masculin": "M", "Féminin": "F", "Autre / Non précisé": "Autre"}

        chief_complaint = st.text_area(
            "Motif de consultation principal *",
            placeholder="Décrivez le motif de consultation (ex: douleur thoracique depuis 2 heures, fièvre persistante…)",
            height=110,
            value=st.session_state.get("def_complaint", ""),
        )

        st.markdown("</div>", unsafe_allow_html=True)

        col_btn, _ = st.columns([1, 2])
        with col_btn:
            start_disabled = not (patient_name and chief_complaint and st.session_state.api_available)
            if st.button(
                "🚀 Démarrer la Consultation",
                disabled=start_disabled,
                use_container_width=True,
            ):
                _start_consultation(
                    patient_name=patient_name,
                    patient_age=int(patient_age),
                    patient_gender=gender_map[patient_gender],
                    chief_complaint=chief_complaint,
                )

    with col_info:
        # Workflow
        st.markdown("""
        <div class='card'>
            <div class='card-title'>⚡ Workflow du Système</div>
            <div class='workflow-step'>
                <div class='workflow-icon blue'>⚙️</div>
                <div>
                    <div class='workflow-title'>Superviseur Clinique</div>
                    <div class='workflow-desc'>Orchestre l'ensemble du workflow</div>
                </div>
            </div>
            <div class='workflow-step'>
                <div class='workflow-icon teal'>📋</div>
                <div>
                    <div class='workflow-title'>Assistant Clinique</div>
                    <div class='workflow-desc'>Pose 5 questions médicales ciblées</div>
                </div>
            </div>
            <div class='workflow-step'>
                <div class='workflow-icon purple'>👨‍⚕️</div>
                <div>
                    <div class='workflow-title'>Revue Médicale</div>
                    <div class='workflow-desc'>Validation par le médecin référent</div>
                </div>
            </div>
            <div class='workflow-step'>
                <div class='workflow-icon green'>📄</div>
                <div>
                    <div class='workflow-title'>Module de Rapport</div>
                    <div class='workflow-desc'>Rapport clinique final structuré</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Services Cliniques
        st.markdown("""
        <div class='card'>
            <div class='card-title'>⚙️ Services Cliniques</div>
            <div>
                <span class='tech-badge'>🏥 Consultation</span>
                <span class='tech-badge'>📋 Anamnèse</span>
                <span class='tech-badge'>👨‍⚕️ Revue Médicale</span>
                <span class='tech-badge'>📄 Rapport Clinique</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Cas de démo
        st.markdown("<div class='card'><div class='card-title'>🧪 Cas de Démonstration</div>", unsafe_allow_html=True)

        demo_cases = {
            "Douleur thoracique": {
                "name": "Marie Leblanc", "age": 52, "gender": "Féminin",
                "chief_complaint": "Douleur thoracique depuis 1 heure, irradiant vers l'épaule gauche",
                "desc": "52 ans · Douleur constrictive, irradiation bras gauche"
            },
            "Fièvre persistante": {
                "name": "Paul Martin", "age": 28, "gender": "Masculin",
                "chief_complaint": "Fièvre à 39.5°C depuis 3 jours avec fatigue intense",
                "desc": "28 ans · T° 39.5°C, asthénie marquée"
            },
            "Céphalées intenses": {
                "name": "Sophie Durand", "age": 35, "gender": "Féminin",
                "chief_complaint": "Maux de tête très intenses apparus brutalement avec nausées",
                "desc": "35 ans · Céphalée en coup de tonnerre + nausées"
            },
        }

        demo_choice = st.selectbox(
            "Charger un cas de démo",
            options=["— Sélectionner —"] + list(demo_cases.keys()),
            key="demo_choice"
        )

        if demo_choice != "— Sélectionner —" and st.button("📂 Charger ce cas", use_container_width=True):
            case = demo_cases[demo_choice]
            st.session_state["def_name"]      = case["name"]
            st.session_state["def_age"]       = case["age"]
            st.session_state["def_gender"]    = case["gender"]
            st.session_state["def_complaint"] = case["chief_complaint"]
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)


def _start_consultation(patient_name, patient_age, patient_gender, chief_complaint):
    """Lance la consultation via l'API backend."""
    with st.spinner("🚀 Démarrage de la consultation…"):
        try:
            session_resp = api.start_session()
            thread_id = session_resp["thread_id"]

            patient_info = {
                "name": patient_name,
                "age": patient_age,
                "gender": patient_gender,
                "chief_complaint": chief_complaint,
            }

            response = api.start_consultation(thread_id, patient_info)

            st.session_state.thread_id           = thread_id
            st.session_state.patient_info        = patient_info
            st.session_state.current_status      = response.get("status")
            st.session_state.current_interrupt   = response.get("current_interrupt")
            st.session_state.state               = response.get("state", {})
            st.session_state.error               = None
            st.session_state.consultation_history = []
            st.session_state.page                = "consultation"
            st.rerun()

        except requests.exceptions.ConnectionError:
            st.error("❌ Impossible de se connecter au backend. Vérifiez que l'API est démarrée.")
        except Exception as e:
            st.error(f"❌ Erreur lors du démarrage : {str(e)}")


# ══════════════════════════════════════════════════════════════════════════════
# ÉCRAN 2 — CONSULTATION (QUESTIONS / RÉPONSES PATIENT)
# ══════════════════════════════════════════════════════════════════════════════
def render_consultation():
    pi             = st.session_state.patient_info
    state          = st.session_state.state
    interrupt_data = st.session_state.current_interrupt

    # Redirections automatiques
    if st.session_state.current_status == "awaiting_physician":
        st.session_state.page = "physician"
        st.rerun(); return
    if st.session_state.current_status == "complete":
        st.session_state.page = "report"
        st.rerun(); return

    # Header
    st.markdown(f"""
    <div class='hero-card'>
        <h1>💬 Consultation en Cours</h1>
        <p>Patient : <strong>{pi.get('name', '—')}</strong> · {pi.get('age', '—')} ans · {pi.get('chief_complaint', '—')[:60]}</p>
    </div>
    """, unsafe_allow_html=True)

    col_main, col_aside = st.columns([3, 2], gap="large")

    with col_main:
        # Progress
        q_count    = state.get("question_count", 0)
        total_q    = 5
        pct        = int((q_count / total_q) * 100)

        st.markdown(f"""
        <div class='progress-wrap'>
            <div class='progress-header'>
                <span class='progress-label'>📊 Progression de l'anamnèse — Question {q_count}/{total_q}</span>
                <span class='progress-pct'>{pct}%</span>
            </div>
            <div class='progress-track'>
                <div class='progress-bar' style='width:{pct}%'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Question courante
        if interrupt_data and interrupt_data.get("type") == "patient_question":
            question_text = interrupt_data.get("question", "")
            q_num = interrupt_data.get("question_number", q_count + 1)

            st.markdown(f"""
            <div class='question-card'>
                <div class='question-label'>🩺 Question {q_num} sur {total_q}</div>
                <div class='question-text'>{question_text}</div>
            </div>
            """, unsafe_allow_html=True)

            answer = st.text_area(
                "Votre réponse",
                placeholder="Décrivez votre réponse en détail…",
                height=110,
                key=f"answer_q{q_num}",
                label_visibility="collapsed",
            )

            col_send, col_skip = st.columns([3, 1])
            with col_send:
                if st.button(
                    "📤 Envoyer la réponse",
                    disabled=not answer.strip(),
                    use_container_width=True,
                ):
                    _send_patient_answer(answer.strip(), q_num)
            with col_skip:
                if st.button("⏭️ Passer", use_container_width=True):
                    _send_patient_answer("Pas de réponse disponible.", q_num)

        elif st.session_state.current_status in ["running", "questioning"]:
            with st.spinner("🔄 L'assistant clinique prépare la prochaine question…"):
                time.sleep(2)
                _refresh_state()
        else:
            st.info("🔄 Récupération de l'état de la consultation…")
            if st.button("↻ Actualiser"):
                _refresh_state()

    with col_aside:
        # Historique
        patient_responses = state.get("patient_responses", [])
        if patient_responses:
            st.markdown("<div class='card'><div class='card-title'>📝 Historique Q&A</div>", unsafe_allow_html=True)
            for i, resp in enumerate(reversed(patient_responses)):
                actual_i = len(patient_responses) - i
                st.markdown(f"""
                <div class='qa-item'>
                    <div class='qa-q'>Q{actual_i} — {resp['question'][:70]}{'…' if len(resp['question']) > 70 else ''}</div>
                    <div class='qa-a'>{resp['answer'][:120]}{'…' if len(resp['answer']) > 120 else ''}</div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # Fiche patient
        st.markdown(f"""
        <div class='card'>
            <div class='card-title'>👤 Patient</div>
            <div style='font-size:1.1rem;font-weight:800;color:var(--text-dark);letter-spacing:-0.03em;'>
                {pi.get('name', '—')}
            </div>
            <div style='font-size:0.8rem;color:var(--text-soft);margin:0.3rem 0 0.75rem;'>
                {pi.get('age', '—')} ans · {pi.get('gender', '—')}
            </div>
            <div style='font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.07em;color:var(--text-muted);margin-bottom:0.3rem;'>
                Motif de consultation
            </div>
            <div style='font-size:0.85rem;color:var(--text-mid);line-height:1.5;'>
                {pi.get('chief_complaint', '—')}
            </div>
        </div>
        """, unsafe_allow_html=True)


def _send_patient_answer(answer: str, q_num: int):
    with st.spinner(f"📤 Enregistrement réponse {q_num}…"):
        try:
            response = api.resume_consultation(
                thread_id=st.session_state.thread_id,
                resume_value=answer,
            )
            new_status = response.get("status")
            st.session_state.current_status    = new_status
            st.session_state.current_interrupt = response.get("current_interrupt")
            st.session_state.state             = response.get("state", {})

            if new_status == "awaiting_physician":
                st.session_state.page = "physician"
            elif new_status == "complete":
                st.session_state.page = "report"
            st.rerun()
        except Exception as e:
            st.error(f"❌ Erreur : {str(e)}")


def _refresh_state():
    try:
        response = api.get_state(st.session_state.thread_id)
        st.session_state.current_status    = response.get("status")
        st.session_state.current_interrupt = response.get("current_interrupt")
        st.session_state.state             = response.get("state", {})
        st.rerun()
    except Exception as e:
        st.error(f"❌ Erreur d'actualisation : {str(e)}")


# ══════════════════════════════════════════════════════════════════════════════
# ÉCRAN 3 — REVUE MÉDECIN (HUMAN-IN-THE-LOOP)
# ══════════════════════════════════════════════════════════════════════════════
def render_physician_review():
    state          = st.session_state.state
    pi             = st.session_state.patient_info
    interrupt_data = st.session_state.current_interrupt

    st.markdown("""
    <div class='screen-header-purple'>
        <h1>👨‍⚕️ Revue Médicale</h1>
        <p>Examen du dossier clinique et validation du plan de soins</p>
    </div>
    """, unsafe_allow_html=True)

    if interrupt_data and "dossier" in interrupt_data:
        dossier            = interrupt_data["dossier"]
        diagnostic_summary = dossier.get("diagnostic_summary", state.get("diagnostic_summary", ""))
        interim_care       = dossier.get("interim_care",        state.get("interim_care",        ""))
    else:
        diagnostic_summary = state.get("diagnostic_summary", "")
        interim_care       = state.get("interim_care",        "")

    patient_responses = state.get("patient_responses", [])

    col_dossier, col_review = st.columns([3, 2], gap="large")

    with col_dossier:
        # Anamnèse
        with st.expander("📋 Anamnèse Complète — 5 Questions / Réponses", expanded=True):
            if patient_responses:
                for i, resp in enumerate(patient_responses):
                    st.markdown(f"""
                    <div class='qa-item'>
                        <div class='qa-q'>Q{i+1} — {resp['question']}</div>
                        <div class='qa-a'>{resp['answer']}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown("<div style='color:var(--text-muted);font-size:0.85rem;'>Aucune réponse enregistrée.</div>", unsafe_allow_html=True)

        # Synthèse clinique
        st.markdown("""
        <div class='card'>
            <div class='card-title'>🔬 Synthèse Clinique Préliminaire</div>
        """, unsafe_allow_html=True)
        if diagnostic_summary:
            st.markdown(f"""
            <div style='background:#eff6ff;border-left:3px solid #0071e3;border-radius:8px;
                        padding:1rem 1.2rem;font-size:0.88rem;color:#1e40af;line-height:1.7;
                        max-height:260px;overflow-y:auto;'>
                {diagnostic_summary.replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("<div style='color:var(--text-muted);font-size:0.85rem;'>Synthèse non disponible.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # Recommandation intermédiaire
        st.markdown("""
        <div class='card'>
            <div class='card-title'>💊 Recommandation Intermédiaire</div>
        """, unsafe_allow_html=True)
        if interim_care:
            st.markdown(f"""
            <div style='background:#f5f3ff;border-left:3px solid #7c3aed;border-radius:8px;
                        padding:1rem 1.2rem;font-size:0.88rem;color:#4c1d95;line-height:1.7;
                        max-height:220px;overflow-y:auto;'>
                {interim_care.replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("<div style='color:var(--text-muted);font-size:0.85rem;'>Recommandation non disponible.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_review:
        # Résumé patient
        st.markdown(f"""
        <div class='card'>
            <div class='card-title'>👤 Patient</div>
            <div style='font-size:1.15rem;font-weight:800;color:var(--text-dark);letter-spacing:-0.03em;'>
                {pi.get('name', '—')}
            </div>
            <div style='font-size:0.82rem;color:var(--text-soft);margin:0.3rem 0 0.75rem;'>
                {pi.get('age', '—')} ans · {pi.get('gender', '—')} · {len(patient_responses)}/5 questions
            </div>
            <div style='font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.07em;
                        color:var(--text-muted);margin-bottom:0.3rem;'>
                Motif principal
            </div>
            <div style='font-size:0.85rem;color:var(--text-mid);line-height:1.5;'>
                {pi.get('chief_complaint', '—')}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Formulaire médecin
        st.markdown("""
        <div class='card'>
            <div class='card-title'>✍️ Saisie Médicale</div>
        """, unsafe_allow_html=True)

        physician_treatment = st.text_area(
            "Traitement et conduite à tenir *",
            placeholder=(
                "Décrivez le traitement et la conduite à tenir recommandés.\n\n"
                "Ex :\n— Consultation cardiologique urgente\n"
                "— ECG et bilan biologique\n— Surveillance des constantes\n"
                "— En cas d'aggravation : SAMU 15"
            ),
            height=160,
            key="physician_treatment_input",
        )

        physician_notes = st.text_area(
            "Notes cliniques complémentaires",
            placeholder="Observations, points d'attention, suivi recommandé…",
            height=100,
            key="physician_notes_input",
        )

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div class='disclaimer-blue'>
            📝 En soumettant, le médecin confirme avoir examiné la synthèse clinique préliminaire.
        </div>
        """, unsafe_allow_html=True)

        submit_disabled = not physician_treatment.strip()
        if st.button(
            "✅ Valider la Revue Médicale",
            disabled=submit_disabled,
            use_container_width=True,
        ):
            _submit_physician_review(physician_treatment.strip(), physician_notes.strip())


def _submit_physician_review(treatment: str, notes: str):
    with st.spinner("📤 Transmission de la revue médicale…"):
        try:
            response = api.resume_consultation(
                thread_id=st.session_state.thread_id,
                resume_value={"treatment": treatment, "notes": notes},
            )
            new_status = response.get("status")
            st.session_state.current_status    = new_status
            st.session_state.current_interrupt = response.get("current_interrupt")
            st.session_state.state             = response.get("state", {})
            st.session_state.page              = "report"
            st.rerun()
        except Exception as e:
            st.error(f"❌ Erreur : {str(e)}")


# ══════════════════════════════════════════════════════════════════════════════
# ÉCRAN 4 — RAPPORT FINAL
# ══════════════════════════════════════════════════════════════════════════════
def render_final_report():
    st.markdown("""
    <div class='screen-header-green'>
        <h1>📊 Rapport Final</h1>
        <p>Rapport de Consultation Clinique</p>
    </div>
    """, unsafe_allow_html=True)

    final_report = st.session_state.state.get("final_report", "")
    pi           = st.session_state.patient_info

    if not final_report:
        with st.spinner("📥 Récupération du rapport final…"):
            try:
                report_resp = api.get_report(st.session_state.thread_id)
                if report_resp.get("status") == 200 or report_resp.get("report"):
                    final_report = report_resp.get("report", "")
                    st.session_state.state["final_report"] = final_report
                elif report_resp.get("status") == "reporting":
                    st.info("⏳ Le rapport est en cours de génération…")
                    if st.button("🔄 Actualiser le rapport"):
                        st.rerun()
                    return
            except Exception:
                try:
                    _refresh_state()
                    final_report = st.session_state.state.get("final_report", "")
                except Exception:
                    pass

    if not final_report:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Actualiser", use_container_width=True):
                _refresh_state()
        with col2:
            st.info(f"📡 Statut actuel : **{st.session_state.current_status}**")
        return

    state    = st.session_state.state
    q_count  = state.get("question_count", 5)

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class='metric-chip'>
            <div class='metric-chip-value'>{pi.get('name', '—').split()[0] if pi.get('name') else '—'}</div>
            <div class='metric-chip-label'>👤 Patient</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class='metric-chip'>
            <div class='metric-chip-value'>{pi.get('age', '—')}</div>
            <div class='metric-chip-label'>🎂 Âge (ans)</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class='metric-chip'>
            <div class='metric-chip-value'>{q_count}/5</div>
            <div class='metric-chip-label'>💬 Questions</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div class='metric-chip'>
            <div class='metric-chip-value' style='color:#10b981;'>✓</div>
            <div class='metric-chip-label'>✅ Statut</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    col_report, col_actions = st.columns([3, 1], gap="large")

    with col_report:
        wrapped_report = f"""
<div class='report-paper'>

{final_report}

</div>
"""
        st.markdown(wrapped_report, unsafe_allow_html=True)

    with col_actions:
        st.download_button(
            label="⬇️ Télécharger (.txt)",
            data=final_report,
            file_name=f"rapport_{st.session_state.thread_id[:8]}_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
            use_container_width=True,
        )

        st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)

        # Résumé traitement médecin
        physician_treatment = state.get("physician_treatment", "")
        if physician_treatment:
            st.markdown(f"""
            <div class='card'>
                <div class='card-title'>💊 Traitement validé</div>
                <div style='font-size:0.82rem;color:var(--text-mid);line-height:1.6;'>
                    {physician_treatment[:220]}{'…' if len(physician_treatment) > 220 else ''}
                </div>
            </div>
            """, unsafe_allow_html=True)



        if st.button("🔄 Nouvelle Consultation", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


# ── Router principal ──────────────────────────────────────────────────────────
def main():
    render_sidebar()

    page   = st.session_state.get("page", "intake")
    status = st.session_state.get("current_status")

    if status == "awaiting_physician" and page == "consultation":
        page = "physician"
        st.session_state.page = "physician"
    elif status == "complete" and page in ["consultation", "physician"]:
        page = "report"
        st.session_state.page = "report"

    if page == "intake":
        render_intake()
    elif page == "consultation":
        render_consultation()
    elif page == "physician":
        render_physician_review()
    elif page == "report":
        render_final_report()
    else:
        render_intake()

    if st.session_state.get("error"):
        st.error(f"❌ {st.session_state.error}")
        st.session_state.error = None


if __name__ == "__main__":
    main()
