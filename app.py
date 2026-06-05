"""
Executive Dashboard -- Main landing page.

Answers: "What's happening right now?"

Displays financial exposure, fraud trends, detection KPIs,
type-level breakdowns, and the highest-value alerts.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Page config (must be first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Fraud Operations & Risk Intelligence Platform",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Imports (after set_page_config)
# ---------------------------------------------------------------------------
from src.database import init_db
from src.case_manager import init_cases_table
from src.styles import (
    apply_theme,
    metric_card,
    section_header,
    chart_layout,
    format_currency,
)
from src.analytics import (
    get_executive_kpis,
    get_exposure_by_type,
    get_top_fraud_transactions,
    get_fraud_amount_distribution,
)
from src.database import get_fraud_by_type, get_fraud_trend
from config import COLORS, CHART_COLORS, APP_TITLE, APP_SUBTITLE

# ---------------------------------------------------------------------------
# Initialization
# ---------------------------------------------------------------------------
init_db()
init_cases_table()
apply_theme()

# ---------------------------------------------------------------------------
# Sidebar branding
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div style="padding:1rem 0.5rem 0.5rem;border-bottom:1px solid #1e293b;'
        'margin-bottom:0.75rem">'
        '<div style="font-size:0.95rem;font-weight:700;color:#f1f5f9;'
        'letter-spacing:-0.01em">Fraud Operations</div>'
        '<div style="font-size:0.72rem;color:#64748b;margin-top:2px">'
        'Risk Intelligence Platform</div></div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    f'<div class="platform-header">'
    f'<div class="platform-title">{APP_TITLE}</div>'
    f'<div class="platform-subtitle">{APP_SUBTITLE}</div>'
    f"</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# KPIs
# ---------------------------------------------------------------------------
kpis = get_executive_kpis()

row1 = st.columns(3)

with row1[0]:
    metric_card(
        "Total Transactions",
        f"{kpis['total_transactions']:,}",
        subtitle="Monitored transaction volume",
        color="neutral",
    )

with row1[1]:
    metric_card(
        "Fraud Cases Detected",
        f"{kpis['fraud_count']:,}",
        subtitle=f"{kpis['fraud_rate']:.3f}% of total volume",
        color="critical",
    )

with row1[2]:
    metric_card(
        "Total Financial Exposure",
        format_currency(kpis["total_exposure"]),
        subtitle="Aggregate value of fraudulent transactions",
        color="critical",
    )

st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

row2 = st.columns(3)

with row2[0]:
    metric_card(
        "Detection Accuracy",
        f"{kpis['model_accuracy']}%",
        subtitle=(
            f"Precision {kpis['model_precision']}%  |  "
            f"Recall {kpis['model_recall']}%"
        ),
        color="info",
    )

with row2[1]:
    metric_card(
        "Estimated Prevented Losses",
        format_currency(kpis["estimated_prevented"]),
        subtitle=f"Based on {kpis['model_recall']}% recall rate",
        color="low",
    )

with row2[2]:
    open_count = kpis["open_cases"]
    metric_card(
        "Active Investigations",
        str(open_count),
        subtitle=f"{kpis['resolved_cases']} cases resolved",
        color="high" if open_count > 0 else "neutral",
    )

st.markdown('<div class="spacer-lg"></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Charts Row 1 -- Trend + Type Breakdown
# ---------------------------------------------------------------------------
section_header(
    "Fraud Activity Analysis",
    "Temporal trends and transaction-type distribution",
)

c1, c2 = st.columns(2)

with c1:
    trend_df = get_fraud_trend(bucket_size=50)
    fig = px.area(
        trend_df,
        x="period_start",
        y="fraud_count",
        labels={"period_start": "Time Period (Step)", "fraud_count": "Fraud Cases"},
        color_discrete_sequence=[COLORS["critical"]],
    )
    fig.update_layout(**chart_layout(), title="Fraud Cases Over Time")
    fig.update_traces(
        fill="tozeroy",
        fillcolor="rgba(239, 68, 68, 0.08)",
        line=dict(width=2),
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    type_df = get_fraud_by_type()
    fig = px.bar(
        type_df,
        x="count",
        y="type",
        orientation="h",
        labels={"count": "Fraud Cases", "type": "Transaction Type"},
        color="type",
        color_discrete_map=CHART_COLORS,
    )
    fig.update_layout(
        **chart_layout(),
        title="Fraud by Transaction Type",
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------------
# Charts Row 2 -- Exposure + High-value alerts
# ---------------------------------------------------------------------------
section_header(
    "Financial Exposure",
    "Loss concentration and highest-value fraud transactions",
)

c3, c4 = st.columns(2)

with c3:
    exposure_df = get_exposure_by_type()
    fig = go.Figure(
        data=[
            go.Pie(
                labels=exposure_df["type"],
                values=exposure_df["total_amount"],
                hole=0.45,
                marker=dict(
                    colors=[
                        CHART_COLORS.get(t, "#64748b")
                        for t in exposure_df["type"]
                    ]
                ),
                textinfo="label+percent",
                textfont=dict(color="#f1f5f9", size=12),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Exposure: $%{value:,.0f}<br>"
                    "Share: %{percent}<extra></extra>"
                ),
            )
        ]
    )
    fig.update_layout(**chart_layout(), title="Exposure by Transaction Type")
    st.plotly_chart(fig, use_container_width=True)

with c4:
    top_df = get_top_fraud_transactions(limit=10)
    display = top_df.copy()
    display["Amount"] = display["amount"].apply(lambda x: f"${x:,.0f}")

    st.markdown(
        '<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;'
        'margin-bottom:8px">Highest-Value Fraud Transactions</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(
        display[["nameOrig", "type", "Amount", "step"]].rename(
            columns={
                "nameOrig": "Transaction ID",
                "type": "Type",
                "step": "Period",
            }
        ),
        use_container_width=True,
        hide_index=True,
        height=370,
    )

# ---------------------------------------------------------------------------
# Charts Row 3 -- Amount distribution
# ---------------------------------------------------------------------------
section_header(
    "Fraud Amount Distribution",
    "Concentration of fraud cases by transaction-value band",
)

amt_df = get_fraud_amount_distribution()
fig = px.bar(
    amt_df,
    x="amount_band",
    y="count",
    labels={"amount_band": "Amount Range", "count": "Fraud Cases"},
    color_discrete_sequence=[COLORS["info"]],
    text="count",
)
fig.update_layout(
    **chart_layout(),
    title="Fraud Cases by Amount Band",
    xaxis_title="",
    yaxis_title="Number of Cases",
)
fig.update_traces(
    textposition="outside",
    textfont=dict(color="#94a3b8", size=11),
)
st.plotly_chart(fig, use_container_width=True)