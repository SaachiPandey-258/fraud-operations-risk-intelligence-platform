"""
Model inference engine with risk scoring and explainability.

Loads the trained RandomForest model and provides:
- Single-transaction scoring with risk tier classification
- Human-readable feature-level explanations ("why was this flagged?")
- Batch scoring for CSV uploads
- Feature importance data
"""

import pandas as pd
import numpy as np
import joblib
import streamlit as st
from config import (
    MODEL_PATH,
    COLUMNS_PATH,
    FEATURE_IMPORTANCE_PATH,
    FEATURE_NAMES,
    RISK_CRITICAL,
    RISK_HIGH,
    RISK_MEDIUM,
)


@st.cache_resource
def get_model():
    """Load and cache the trained model and expected column list."""
    model = joblib.load(MODEL_PATH)
    columns = joblib.load(COLUMNS_PATH)
    return model, columns


# ---------------------------------------------------------------------------
# Feature preparation
# ---------------------------------------------------------------------------

def _prepare_features(tx_dict):
    """Build the 13-feature vector from a raw transaction dict."""
    old_bal = float(tx_dict.get("oldbalanceOrg", 0))
    new_bal = float(tx_dict.get("newbalanceOrig", 0))
    old_dest = float(tx_dict.get("oldbalanceDest", 0))
    new_dest = float(tx_dict.get("newbalanceDest", 0))

    features = {
        "step": float(tx_dict.get("step", 0)),
        "amount": float(tx_dict.get("amount", 0)),
        "oldbalanceOrg": old_bal,
        "newbalanceOrig": new_bal,
        "oldbalanceDest": old_dest,
        "newbalanceDest": new_dest,
        "sender_diff": old_bal - new_bal,
        "receiver_diff": new_dest - old_dest,
    }

    tx_type = str(tx_dict.get("type", ""))
    for t in ("CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"):
        features[f"type_{t}"] = 1 if tx_type == t else 0

    return features


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def score_transaction(tx_dict):
    """Score a single transaction.

    Returns dict with risk_score (0-100), risk_tier, and prediction.
    """
    model, columns = get_model()
    features = _prepare_features(tx_dict)
    df = pd.DataFrame([features])[columns]

    prediction = int(model.predict(df)[0])
    probability = float(model.predict_proba(df)[0][1])
    risk_score = round(probability * 100, 2)

    return {
        "risk_score": risk_score,
        "risk_tier": get_risk_tier(risk_score),
        "prediction": prediction,
    }


def get_risk_tier(score):
    """Map a 0-100 risk score to a tier label."""
    if score >= RISK_CRITICAL:
        return "CRITICAL"
    elif score >= RISK_HIGH:
        return "HIGH"
    elif score >= RISK_MEDIUM:
        return "MEDIUM"
    return "LOW"


# ---------------------------------------------------------------------------
# Explainability
# ---------------------------------------------------------------------------

def explain_transaction(tx_dict):
    """Generate ranked, human-readable risk explanations.

    Returns a list of dicts sorted by feature importance (descending),
    each containing: feature, display_name, importance (%), value, explanation.
    """
    features = _prepare_features(tx_dict)
    fi_df = get_feature_importance_df()

    explanations = []
    for _, row in fi_df.iterrows():
        feature = row["Feature"]
        importance = row["Importance"]

        if importance < 0.01:
            continue

        value = features.get(feature, 0)
        explanation = _generate_explanation(feature, value, tx_dict)

        explanations.append({
            "feature": feature,
            "display_name": row["DisplayName"],
            "importance": round(importance * 100, 1),
            "value": value,
            "explanation": explanation,
        })

    return explanations


def _generate_explanation(feature, value, tx_dict):
    """Produce a contextual, analyst-friendly sentence for one feature."""
    amount = float(tx_dict.get("amount", 0))
    old_bal = float(tx_dict.get("oldbalanceOrg", 0))
    new_bal_orig = float(tx_dict.get("newbalanceOrig", 0))

    if feature == "sender_diff":
        if old_bal > 0:
            pct = (value / old_bal) * 100
            if pct >= 99:
                return (
                    f"Complete balance depletion -- sender lost 100% of funds "
                    f"(${value:,.0f} withdrawn)"
                )
            elif pct >= 75:
                return (
                    f"Severe balance reduction -- {pct:.0f}% of sender funds "
                    f"depleted (${value:,.0f})"
                )
            return (
                f"Sender balance decreased by ${value:,.0f} "
                f"({pct:.0f}% of original balance)"
            )
        if value > 0:
            return f"Sender balance decreased by ${value:,.0f}"
        return "No significant sender balance change"

    if feature == "amount":
        if value >= 1_000_000:
            return f"High-value transaction of ${value:,.0f} exceeds $1M threshold"
        if value >= 200_000:
            return f"Elevated transaction amount: ${value:,.0f}"
        return f"Transaction amount: ${value:,.0f}"

    if feature == "oldbalanceOrg":
        return f"Sender held ${value:,.0f} before the transaction"

    if feature == "receiver_diff":
        if value > 0:
            return f"Receiver balance increased by ${value:,.0f}"
        if value == 0 and amount > 0:
            return (
                "Receiver balance unchanged despite incoming funds -- "
                "possible intermediary account"
            )
        return f"Receiver balance change: ${value:,.0f}"

    if feature == "newbalanceOrig":
        if value == 0 and old_bal > 0:
            return "Sender account fully emptied after this transaction"
        return f"Sender retained ${value:,.0f} after the transaction"

    if feature == "step":
        return f"Transaction occurred at time period {int(value)}"

    if feature == "type_TRANSFER":
        if value == 1:
            return "TRANSFER transactions account for 49.9% of all detected fraud"
        return "Non-transfer transaction type"

    if feature == "type_CASH_OUT":
        if value == 1:
            return "CASH_OUT transactions account for 50.1% of all detected fraud"
        return "Non-cash-out transaction type"

    if feature.startswith("type_"):
        type_name = feature.replace("type_", "")
        if value == 1:
            return f"{type_name} transaction -- historically minimal fraud association"
        return f"Not a {type_name} transaction"

    if feature == "newbalanceDest":
        return f"Receiver balance after transaction: ${value:,.0f}"

    if feature == "oldbalanceDest":
        return f"Receiver balance before transaction: ${value:,.0f}"

    return f"Feature value: {value:,.2f}"


# ---------------------------------------------------------------------------
# Batch scoring
# ---------------------------------------------------------------------------

def batch_score(df):
    """Score an entire DataFrame of transactions.

    Expects columns: step, type, amount, oldbalanceOrg, newbalanceOrig,
    oldbalanceDest, newbalanceDest.

    Returns the original DataFrame with RiskScore, RiskTier, and Prediction
    columns appended.
    """
    model, columns = get_model()
    scored = df.copy()

    # Derived features
    scored["sender_diff"] = scored["oldbalanceOrg"] - scored["newbalanceOrig"]
    scored["receiver_diff"] = scored["newbalanceDest"] - scored["oldbalanceDest"]

    # One-hot encode type
    if "type" in scored.columns:
        model_input = pd.get_dummies(scored, columns=["type"])
    else:
        model_input = scored.copy()

    # Align to model schema
    for col in columns:
        if col not in model_input.columns:
            model_input[col] = 0
    model_input = model_input[columns]

    predictions = model.predict(model_input)
    probabilities = model.predict_proba(model_input)[:, 1]

    scored["RiskScore"] = (probabilities * 100).round(2)
    scored["RiskTier"] = scored["RiskScore"].apply(get_risk_tier)
    scored["Prediction"] = predictions

    # Drop temp columns from the output
    scored.drop(columns=["sender_diff", "receiver_diff"], inplace=True, errors="ignore")

    return scored


# ---------------------------------------------------------------------------
# Feature importance
# ---------------------------------------------------------------------------

@st.cache_data(ttl=600)
def get_feature_importance_df():
    """Load feature importance CSV with human-readable display names."""
    df = pd.read_csv(FEATURE_IMPORTANCE_PATH)
    df["DisplayName"] = df["Feature"].map(FEATURE_NAMES).fillna(df["Feature"])
    return df.sort_values("Importance", ascending=False).reset_index(drop=True)
