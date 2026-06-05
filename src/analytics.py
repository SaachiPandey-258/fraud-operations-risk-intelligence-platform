"""
Business analytics and KPI aggregation layer.

Combines raw database statistics, model metrics, and case data into
decision-ready KPIs for the executive dashboard and exposure analysis.
"""

import pandas as pd
import streamlit as st
from config import MODEL_ACCURACY, MODEL_PRECISION, MODEL_RECALL
from src.database import (
    get_connection,
    get_dashboard_stats,
    get_fraud_by_type,
    get_high_risk_transactions,
)
from src.case_manager import get_case_stats


def get_executive_kpis():
    """Comprehensive KPI bundle for the executive dashboard.

    Merges database aggregates, model performance figures, estimated
    prevented/undetected losses, and active case counts.
    """
    stats = get_dashboard_stats()
    cases = get_case_stats()

    kpis = dict(stats)  # shallow copy
    kpis["model_accuracy"] = MODEL_ACCURACY
    kpis["model_precision"] = MODEL_PRECISION
    kpis["model_recall"] = MODEL_RECALL
    kpis["estimated_prevented"] = (MODEL_RECALL / 100) * stats["total_exposure"]
    kpis["estimated_undetected"] = (
        (100 - MODEL_RECALL) / 100
    ) * stats["total_exposure"]
    kpis["open_cases"] = (
        cases.get("OPEN", 0)
        + cases.get("INVESTIGATING", 0)
        + cases.get("ESCALATED", 0)
    )
    kpis["resolved_cases"] = (
        cases.get("RESOLVED", 0) + cases.get("FALSE_POSITIVE", 0)
    )
    kpis["case_stats"] = cases
    return kpis


@st.cache_data(ttl=300)
def get_fraud_amount_distribution():
    """Fraud counts and exposure bucketed by transaction-amount ranges."""
    conn = get_connection()
    return pd.read_sql(
        """
        SELECT
            CASE
                WHEN amount < 100000   THEN '< $100K'
                WHEN amount < 500000   THEN '$100K-$500K'
                WHEN amount < 1000000  THEN '$500K-$1M'
                WHEN amount < 2000000  THEN '$1M-$2M'
                WHEN amount < 5000000  THEN '$2M-$5M'
                WHEN amount < 8000000  THEN '$5M-$8M'
                ELSE '$8M+'
            END AS amount_band,
            COUNT(*)    AS count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE isFraud = 1
        GROUP BY amount_band
        ORDER BY MIN(amount)
        """,
        conn,
    )


@st.cache_data(ttl=300)
def get_exposure_by_type():
    """Financial exposure with percentage-of-total per transaction type."""
    df = get_fraud_by_type()
    total = df["total_amount"].sum()
    df["pct_of_total"] = (df["total_amount"] / total * 100).round(1) if total else 0
    return df


def get_top_fraud_transactions(limit=10):
    """Convenience wrapper -- top N fraud transactions by amount."""
    return get_high_risk_transactions(limit=limit)
