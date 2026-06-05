"""
Centralized configuration for the Fraud Operations & Risk Intelligence Platform.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# File Paths
# ---------------------------------------------------------------------------
DB_PATH = os.path.join(BASE_DIR, "fraud.db")
MODEL_PATH = os.path.join(BASE_DIR, "models", "fraud_model.pkl")
COLUMNS_PATH = os.path.join(BASE_DIR, "models", "columns.pkl")
FEATURE_IMPORTANCE_PATH = os.path.join(BASE_DIR, "feature_importance.csv")

# ---------------------------------------------------------------------------
# Model Performance (from training evaluation)
# ---------------------------------------------------------------------------
MODEL_ACCURACY = 99.57
MODEL_PRECISION = 98.0
MODEL_RECALL = 99.0
MODEL_F1 = 98.5

# ---------------------------------------------------------------------------
# Risk Score Thresholds
# ---------------------------------------------------------------------------
RISK_CRITICAL = 90
RISK_HIGH = 70
RISK_MEDIUM = 40

# ---------------------------------------------------------------------------
# Case Management
# ---------------------------------------------------------------------------
CASE_STATUSES = ["OPEN", "INVESTIGATING", "ESCALATED", "RESOLVED", "FALSE_POSITIVE"]

# ---------------------------------------------------------------------------
# Color Palette
# ---------------------------------------------------------------------------
COLORS = {
    "critical": "#ef4444",
    "high": "#f59e0b",
    "medium": "#eab308",
    "low": "#22c55e",
    "neutral": "#64748b",
    "info": "#3b82f6",
    "bg_primary": "#0a0e17",
    "bg_card": "#111827",
    "bg_card_hover": "#1a2332",
    "border": "#1e293b",
    "text_primary": "#f1f5f9",
    "text_secondary": "#94a3b8",
    "accent": "#3b82f6",
}

CHART_COLORS = {
    "TRANSFER": "#8b5cf6",
    "CASH_OUT": "#f59e0b",
    "PAYMENT": "#22c55e",
    "CASH_IN": "#06b6d4",
    "DEBIT": "#64748b",
    "fraud": "#ef4444",
    "legitimate": "#3b82f6",
}

# ---------------------------------------------------------------------------
# Feature Display Names
# ---------------------------------------------------------------------------
FEATURE_NAMES = {
    "sender_diff": "Sender Balance Change",
    "oldbalanceOrg": "Sender Original Balance",
    "amount": "Transaction Amount",
    "receiver_diff": "Receiver Balance Change",
    "newbalanceOrig": "Sender Remaining Balance",
    "step": "Transaction Time Period",
    "type_TRANSFER": "Transfer Transaction",
    "newbalanceDest": "Receiver New Balance",
    "oldbalanceDest": "Receiver Original Balance",
    "type_CASH_OUT": "Cash-Out Transaction",
    "type_PAYMENT": "Payment Transaction",
    "type_CASH_IN": "Cash-In Transaction",
    "type_DEBIT": "Debit Transaction",
}

# ---------------------------------------------------------------------------
# Application Metadata
# ---------------------------------------------------------------------------
APP_TITLE = "Fraud Operations & Risk Intelligence Platform"
APP_SUBTITLE = "Real-time fraud monitoring, risk assessment, and investigation management"