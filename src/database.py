"""
Database access layer for the Fraud Operations Platform.

Provides cached, parameterized SQL queries against the fraud.db SQLite database.
All aggregate queries use @st.cache_data with a 300-second TTL to avoid
re-scanning 6.3M rows on every interaction.
"""

import sqlite3
import pandas as pd
import streamlit as st
from config import DB_PATH


@st.cache_resource
def get_connection():
    """Return a thread-safe, cached database connection."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA cache_size=-64000")  # 64 MB cache
    return conn


def init_db():
    """Create performance indexes if they don't already exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_fraud_type "
        "ON transactions(isFraud, type)"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_fraud_amount "
        "ON transactions(isFraud, amount DESC)"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_amount "
        "ON transactions(amount)"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_name_orig "
        "ON transactions(nameOrig)"
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Cached aggregate queries
# ---------------------------------------------------------------------------

@st.cache_data(ttl=300)
def get_dashboard_stats():
    """Core statistics for the executive dashboard.

    Returns dict with: total_transactions, fraud_count, fraud_rate,
    total_exposure, avg_fraud_amount, max_fraud_amount.
    """
    conn = get_connection()

    total = pd.read_sql(
        "SELECT COUNT(*) AS total FROM transactions", conn
    ).iloc[0]["total"]

    fraud_row = pd.read_sql(
        "SELECT COUNT(*) AS cnt, "
        "       SUM(amount) AS exposure, "
        "       AVG(amount) AS avg_amt, "
        "       MAX(amount) AS max_amt "
        "FROM transactions WHERE isFraud = 1",
        conn,
    ).iloc[0]

    total = int(total)
    fraud_count = int(fraud_row["cnt"])

    return {
        "total_transactions": total,
        "fraud_count": fraud_count,
        "fraud_rate": (fraud_count / total) * 100 if total else 0,
        "total_exposure": float(fraud_row["exposure"] or 0),
        "avg_fraud_amount": float(fraud_row["avg_amt"] or 0),
        "max_fraud_amount": float(fraud_row["max_amt"] or 0),
    }


@st.cache_data(ttl=300)
def get_fraud_by_type():
    """Fraud case counts and exposure grouped by transaction type."""
    conn = get_connection()
    return pd.read_sql(
        "SELECT type, "
        "       COUNT(*) AS count, "
        "       SUM(amount) AS total_amount, "
        "       AVG(amount) AS avg_amount "
        "FROM transactions "
        "WHERE isFraud = 1 "
        "GROUP BY type "
        "ORDER BY count DESC",
        conn,
    )


@st.cache_data(ttl=300)
def get_fraud_trend(bucket_size=50):
    """Fraud counts bucketed by time-step intervals."""
    conn = get_connection()
    bucket = int(bucket_size)
    return pd.read_sql(
        f"SELECT (step / {bucket}) * {bucket} AS period_start, "
        f"       COUNT(CASE WHEN isFraud = 1 THEN 1 END) AS fraud_count, "
        f"       COUNT(*) AS total_count "
        f"FROM transactions "
        f"GROUP BY period_start "
        f"ORDER BY period_start",
        conn,
    )


@st.cache_data(ttl=300)
def get_high_risk_transactions(limit=20):
    """Top fraud transactions ordered by amount descending."""
    conn = get_connection()
    return pd.read_sql(
        "SELECT nameOrig, nameDest, type, amount, step, "
        "       oldbalanceOrg, newbalanceOrig, "
        "       oldbalanceDest, newbalanceDest, isFraud "
        "FROM transactions "
        "WHERE isFraud = 1 "
        "ORDER BY amount DESC "
        "LIMIT ?",
        conn,
        params=[limit],
    )


# ---------------------------------------------------------------------------
# Interactive (uncached) queries
# ---------------------------------------------------------------------------

def search_transactions(
    type_filter=None,
    min_amount=0,
    max_amount=None,
    fraud_only=False,
    limit=100,
):
    """Filter transactions with parameterized SQL.  Not cached because
    filter combinations are user-driven and highly variable."""
    conn = get_connection()

    conditions = ["amount >= ?"]
    params = [min_amount]

    if type_filter and type_filter != "All":
        conditions.append("type = ?")
        params.append(type_filter)

    if max_amount is not None and max_amount > 0:
        conditions.append("amount <= ?")
        params.append(max_amount)

    if fraud_only:
        conditions.append("isFraud = 1")

    where = " AND ".join(conditions)
    params.append(limit)

    return pd.read_sql(
        f"SELECT nameOrig, nameDest, type, amount, step, "
        f"       oldbalanceOrg, newbalanceOrig, "
        f"       oldbalanceDest, newbalanceDest, "
        f"       isFraud, isFlaggedFraud "
        f"FROM transactions "
        f"WHERE {where} "
        f"ORDER BY amount DESC "
        f"LIMIT ?",
        conn,
        params=params,
    )


def get_transaction_details(name_orig):
    """Retrieve a single transaction row by sender ID."""
    conn = get_connection()
    return pd.read_sql(
        "SELECT * FROM transactions WHERE nameOrig = ? LIMIT 1",
        conn,
        params=[name_orig],
    )
