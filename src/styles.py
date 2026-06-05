"""
Professional FinTech dark-theme styling and UI component helpers.

Provides CSS injection, custom metric cards, status badges, risk indicators,
and consistent Plotly chart layouts for the fraud operations platform.
"""

import streamlit as st
from config import COLORS, RISK_CRITICAL, RISK_HIGH, RISK_MEDIUM


def apply_theme():
    """Inject comprehensive professional FinTech dark theme CSS."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* ------------------------------------------------------------------ */
    /* Global                                                              */
    /* ------------------------------------------------------------------ */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    .main {
        background-color: #0a0e17;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 100%;
    }

    /* ------------------------------------------------------------------ */
    /* Sidebar                                                             */
    /* ------------------------------------------------------------------ */
    section[data-testid="stSidebar"] {
        background-color: #0d1117;
        border-right: 1px solid #1e293b;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1rem;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
        color: #94a3b8 !important;
        font-weight: 500;
        padding: 0.6rem 1rem;
        border-radius: 6px;
        transition: all 0.15s ease;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
        background-color: #1e293b;
        color: #f1f5f9 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-selected="true"] {
        background-color: rgba(59, 130, 246, 0.15);
        color: #3b82f6 !important;
        font-weight: 600;
    }

    /* ------------------------------------------------------------------ */
    /* Typography                                                          */
    /* ------------------------------------------------------------------ */
    h1, h2, h3 {
        color: #f1f5f9 !important;
        font-weight: 600 !important;
    }

    h1 {
        font-size: 1.75rem !important;
        letter-spacing: -0.02em;
    }

    h2 {
        font-size: 1.35rem !important;
    }

    h3 {
        font-size: 1.1rem !important;
    }

    p, li, span {
        color: #cbd5e1;
    }

    /* ------------------------------------------------------------------ */
    /* Native st.metric override                                           */
    /* ------------------------------------------------------------------ */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #111827 0%, #1a1f2e 100%);
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 16px 20px;
    }

    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }

    [data-testid="stMetricValue"] {
        color: #f1f5f9 !important;
        font-size: 1.4rem !important;
        font-weight: 700 !important;
    }

    /* ------------------------------------------------------------------ */
    /* Data tables                                                         */
    /* ------------------------------------------------------------------ */
    .stDataFrame {
        border: 1px solid #1e293b;
        border-radius: 8px;
    }

    [data-testid="stDataFrame"] > div {
        border-radius: 8px;
        overflow: hidden;
    }

    /* ------------------------------------------------------------------ */
    /* Buttons                                                             */
    /* ------------------------------------------------------------------ */
    .stButton > button {
        background-color: #3b82f6;
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        font-size: 0.85rem;
        letter-spacing: 0.01em;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background-color: #2563eb;
        box-shadow: 0 4px 14px rgba(59, 130, 246, 0.35);
        transform: translateY(-1px);
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    .stDownloadButton > button {
        background-color: #059669;
        border: none;
        border-radius: 6px;
        font-weight: 500;
        transition: all 0.2s ease;
    }

    .stDownloadButton > button:hover {
        background-color: #047857;
        box-shadow: 0 4px 14px rgba(5, 150, 105, 0.35);
    }

    /* ------------------------------------------------------------------ */
    /* Inputs                                                              */
    /* ------------------------------------------------------------------ */
    .stSelectbox > div > div,
    .stNumberInput > div > div > input,
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: #111827 !important;
        border-color: #1e293b !important;
        color: #f1f5f9 !important;
        border-radius: 6px;
    }

    .stSelectbox label,
    .stNumberInput label,
    .stTextInput label,
    .stTextArea label,
    .stCheckbox label,
    .stFileUploader label {
        color: #94a3b8 !important;
        font-weight: 500;
        font-size: 0.82rem;
    }

    /* ------------------------------------------------------------------ */
    /* Tabs                                                                */
    /* ------------------------------------------------------------------ */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background-color: #111827;
        border-radius: 8px;
        padding: 4px;
        border: 1px solid #1e293b;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 6px;
        color: #94a3b8;
        font-weight: 500;
        font-size: 0.85rem;
        padding: 8px 20px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #3b82f6 !important;
        color: #ffffff !important;
    }

    /* ------------------------------------------------------------------ */
    /* Expanders                                                           */
    /* ------------------------------------------------------------------ */
    .streamlit-expanderHeader {
        background-color: #111827;
        border: 1px solid #1e293b;
        border-radius: 8px;
        font-weight: 500;
        color: #f1f5f9;
    }

    details {
        border: 1px solid #1e293b;
        border-radius: 8px;
        background-color: #111827;
    }

    /* ------------------------------------------------------------------ */
    /* Alerts & Info                                                       */
    /* ------------------------------------------------------------------ */
    .stAlert {
        border-radius: 8px;
    }

    /* ------------------------------------------------------------------ */
    /* Divider                                                             */
    /* ------------------------------------------------------------------ */
    hr {
        border-color: #1e293b !important;
    }

    /* ------------------------------------------------------------------ */
    /* Scrollbar                                                           */
    /* ------------------------------------------------------------------ */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: #0a0e17;
    }
    ::-webkit-scrollbar-thumb {
        background: #334155;
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #475569;
    }

    /* ------------------------------------------------------------------ */
    /* Hide Streamlit defaults                                             */
    /* ------------------------------------------------------------------ */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background-color: #0a0e17;
        border-bottom: 1px solid #1e293b;
    }

    /* ------------------------------------------------------------------ */
    /* Custom component styles                                             */
    /* ------------------------------------------------------------------ */

    /* Platform header */
    .platform-header {
        padding: 0.5rem 0 1.25rem 0;
        border-bottom: 1px solid #1e293b;
        margin-bottom: 1.5rem;
    }

    .platform-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #f1f5f9;
        margin: 0;
        letter-spacing: -0.02em;
        line-height: 1.3;
    }

    .platform-subtitle {
        font-size: 0.85rem;
        color: #64748b;
        margin-top: 0.3rem;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #111827 0%, #1a1f2e 100%);
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 20px 24px;
        position: relative;
        overflow: hidden;
        min-height: 100px;
    }

    .metric-card::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 4px;
    }

    .metric-card.card-critical::before { background: #ef4444; }
    .metric-card.card-high::before    { background: #f59e0b; }
    .metric-card.card-medium::before  { background: #eab308; }
    .metric-card.card-low::before     { background: #22c55e; }
    .metric-card.card-info::before    { background: #3b82f6; }
    .metric-card.card-neutral::before { background: #64748b; }

    .metric-label {
        font-size: 0.7rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        margin-bottom: 10px;
    }

    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #f1f5f9;
        line-height: 1.2;
    }

    .metric-subtitle {
        font-size: 0.78rem;
        color: #64748b;
        margin-top: 8px;
        line-height: 1.4;
    }

    /* Badges */
    .badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.68rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        vertical-align: middle;
    }

    .badge-open           { background: #1e3a5f; color: #93c5fd; }
    .badge-investigating  { background: #78350f; color: #fcd34d; }
    .badge-escalated      { background: #7f1d1d; color: #fca5a5; }
    .badge-resolved       { background: #14532d; color: #86efac; }
    .badge-false-positive { background: #1e293b; color: #94a3b8; }

    .badge-risk-critical  { background: #7f1d1d; color: #fca5a5; }
    .badge-risk-high      { background: #78350f; color: #fcd34d; }
    .badge-risk-medium    { background: #713f12; color: #fde68a; }
    .badge-risk-low       { background: #14532d; color: #86efac; }

    /* Section headers */
    .section-header {
        padding: 0.5rem 0;
        margin: 1.25rem 0 0.75rem 0;
        border-bottom: 1px solid #1e293b;
    }

    .section-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #f1f5f9;
        margin: 0;
    }

    .section-subtitle {
        font-size: 0.78rem;
        color: #64748b;
        margin-top: 3px;
    }

    /* Risk factor cards */
    .risk-factor {
        background-color: #111827;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 14px 16px;
        margin-bottom: 8px;
    }

    .risk-factor-name {
        font-size: 0.82rem;
        font-weight: 600;
        color: #e2e8f0;
    }

    .risk-factor-desc {
        font-size: 0.78rem;
        color: #94a3b8;
        margin-top: 4px;
        line-height: 1.4;
    }

    .risk-bar-track {
        height: 4px;
        background-color: #1e293b;
        border-radius: 2px;
        margin-top: 10px;
        overflow: hidden;
    }

    .risk-bar-fill {
        height: 100%;
        border-radius: 2px;
    }

    /* Transaction detail card */
    .detail-card {
        background-color: #111827;
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 20px;
    }

    .detail-row {
        display: flex;
        justify-content: space-between;
        padding: 9px 0;
        border-bottom: 1px solid #1e293b;
    }

    .detail-row:last-child {
        border-bottom: none;
    }

    .detail-label {
        font-size: 0.78rem;
        color: #94a3b8;
        font-weight: 500;
    }

    .detail-value {
        font-size: 0.82rem;
        color: #f1f5f9;
        font-weight: 600;
    }

    /* Spacer utility */
    .spacer-sm { height: 12px; }
    .spacer-md { height: 20px; }
    .spacer-lg { height: 32px; }

    </style>
    """, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Component Helpers
# ---------------------------------------------------------------------------

def metric_card(title, value, subtitle="", color="neutral"):
    """Render a custom styled metric card with colored left accent border."""
    subtitle_html = f'<div class="metric-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(f"""
    <div class="metric-card card-{color}">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
        {subtitle_html}
    </div>
    """, unsafe_allow_html=True)


def status_badge(status):
    """Return HTML string for a case-status badge."""
    css_class = f"badge-{status.lower().replace('_', '-')}"
    return f'<span class="badge {css_class}">{status.replace("_", " ")}</span>'


def risk_badge(score):
    """Return HTML string for a risk-score badge."""
    if score >= RISK_CRITICAL:
        tier, css = "CRITICAL", "badge-risk-critical"
    elif score >= RISK_HIGH:
        tier, css = "HIGH", "badge-risk-high"
    elif score >= RISK_MEDIUM:
        tier, css = "MEDIUM", "badge-risk-medium"
    else:
        tier, css = "LOW", "badge-risk-low"
    return f'<span class="badge {css}">{score:.0f} &middot; {tier}</span>'


def section_header(title, subtitle=""):
    """Render a styled section divider with title and optional subtitle."""
    subtitle_html = f'<div class="section-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(f"""
    <div class="section-header">
        <div class="section-title">{title}</div>
        {subtitle_html}
    </div>
    """, unsafe_allow_html=True)


def chart_layout():
    """Return a Plotly layout dict for consistent dark-themed charts."""
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", family="Inter, sans-serif", size=12),
        xaxis=dict(gridcolor="#1e293b", zerolinecolor="#1e293b"),
        yaxis=dict(gridcolor="#1e293b", zerolinecolor="#1e293b"),
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8")),
        hoverlabel=dict(bgcolor="#1a1f2e", font=dict(color="#f1f5f9", family="Inter")),
    )


def format_currency(value):
    """Format a numeric value as a human-readable currency string."""
    if abs(value) >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    elif abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    elif abs(value) >= 1_000:
        return f"${value / 1_000:.1f}K"
    else:
        return f"${value:,.0f}"
