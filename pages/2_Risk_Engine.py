"""
Risk Scoring Engine -- Batch transaction scoring.

Answers: "Can I use the model on new data?"

Allows analysts to upload CSV files, score every transaction with the
trained model, view risk distributions, read per-transaction explanations,
and download scored results.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Risk Scoring Engine", layout="wide")

from src.styles import (
    apply_theme,
    metric_card,
    section_header,
    chart_layout,
    risk_badge,
    format_currency,
)
from src.model_engine import (
    batch_score,
    explain_transaction,
    get_feature_importance_df,
    get_risk_tier,
)
from config import COLORS, RISK_CRITICAL, RISK_HIGH, RISK_MEDIUM

apply_theme()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="platform-header">'
    '<div class="platform-title">Risk Scoring Engine</div>'
    '<div class="platform-subtitle">'
    "Score new transactions using the trained fraud detection model"
    "</div></div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Required columns
# ---------------------------------------------------------------------------
REQUIRED_COLS = [
    "step",
    "type",
    "amount",
    "oldbalanceOrg",
    "newbalanceOrig",
    "oldbalanceDest",
    "newbalanceDest",
]

# ---------------------------------------------------------------------------
# Upload section
# ---------------------------------------------------------------------------
section_header(
    "Upload Transaction Data",
    "Provide a CSV file with the required columns listed below",
)

uploaded = st.file_uploader(
    "Select CSV file",
    type=["csv"],
    label_visibility="collapsed",
)

if uploaded is not None:
    try:
        df = pd.read_csv(uploaded)

        # Validate
        missing = [c for c in REQUIRED_COLS if c not in df.columns]
        if missing:
            st.error(
                f"Missing required columns: **{', '.join(missing)}**. "
                "Please check your file and re-upload."
            )
            st.stop()

        # Score
        with st.spinner("Scoring transactions -- this may take a moment for large files..."):
            scored_df = batch_score(df)

        # -- Summary KPIs -------------------------------------------------
        section_header(
            "Scoring Results",
            f"{len(scored_df):,} transactions analyzed",
        )

        critical = int((scored_df["RiskScore"] >= RISK_CRITICAL).sum())
        high = int(
            (
                (scored_df["RiskScore"] >= RISK_HIGH)
                & (scored_df["RiskScore"] < RISK_CRITICAL)
            ).sum()
        )
        medium = int(
            (
                (scored_df["RiskScore"] >= RISK_MEDIUM)
                & (scored_df["RiskScore"] < RISK_HIGH)
            ).sum()
        )
        low = int((scored_df["RiskScore"] < RISK_MEDIUM).sum())

        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            metric_card("Total Scored", f"{len(scored_df):,}", color="neutral")
        with k2:
            metric_card("Critical", str(critical), color="critical")
        with k3:
            metric_card("High Risk", str(high), color="high")
        with k4:
            metric_card("Medium Risk", str(medium), color="medium")
        with k5:
            metric_card("Low Risk", str(low), color="low")

        st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

        # -- Distribution chart + table -----------------------------------
        c1, c2 = st.columns([1, 2])

        with c1:
            tier_order = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
            tier_counts = (
                scored_df["RiskTier"]
                .value_counts()
                .reindex(tier_order, fill_value=0)
            )
            tier_colors = {
                "CRITICAL": COLORS["critical"],
                "HIGH": COLORS["high"],
                "MEDIUM": COLORS["medium"],
                "LOW": COLORS["low"],
            }

            fig = go.Figure(
                data=[
                    go.Pie(
                        labels=tier_counts.index.tolist(),
                        values=tier_counts.values.tolist(),
                        hole=0.45,
                        marker=dict(
                            colors=[
                                tier_colors.get(t, "#64748b")
                                for t in tier_counts.index
                            ]
                        ),
                        textinfo="label+value",
                        textfont=dict(color="#f1f5f9", size=11),
                        hovertemplate=(
                            "<b>%{label}</b><br>"
                            "Count: %{value}<br>"
                            "Share: %{percent}<extra></extra>"
                        ),
                    )
                ]
            )
            fig.update_layout(**chart_layout(), title="Risk Distribution")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            # Prepare display columns
            show_cols = []
            if "nameOrig" in scored_df.columns:
                show_cols.append("nameOrig")
            show_cols.extend(["type", "amount", "RiskScore", "RiskTier"])

            sorted_df = scored_df.sort_values("RiskScore", ascending=False).copy()
            sorted_df["amount"] = sorted_df["amount"].apply(
                lambda x: f"${x:,.0f}"
            )

            rename_map = {
                "nameOrig": "Transaction ID",
                "type": "Type",
                "amount": "Amount",
                "RiskScore": "Risk Score",
                "RiskTier": "Risk Tier",
            }

            st.dataframe(
                sorted_df[show_cols].head(100).rename(columns=rename_map),
                use_container_width=True,
                hide_index=True,
                height=380,
            )

        # -- Risk explanations for top threats ----------------------------
        flagged = scored_df[scored_df["RiskScore"] >= RISK_HIGH]
        if len(flagged) > 0:
            section_header(
                "Risk Explanations",
                "Detailed analysis of the highest-risk transactions",
            )

            top_risks = flagged.nlargest(5, "RiskScore")
            for idx, row in top_risks.iterrows():
                tx_dict = row.to_dict()
                explanations = explain_transaction(tx_dict)
                tx_label = tx_dict.get("nameOrig", f"Row {idx}")
                tier = tx_dict["RiskTier"]
                score = tx_dict["RiskScore"]

                with st.expander(
                    f"{tx_label}  |  Risk Score: {score:.0f}/100  ({tier})"
                ):
                    for exp in explanations[:5]:
                        st.markdown(
                            f"**{exp['display_name']}** "
                            f"({exp['importance']}% importance)  \n"
                            f"{exp['explanation']}"
                        )

        # -- Download -----------------------------------------------------
        st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

        csv_bytes = scored_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Scored Results",
            csv_bytes,
            "scored_transactions.csv",
            "text/csv",
            use_container_width=False,
        )

    except Exception as exc:
        st.error(f"Error processing file: {exc}")

else:
    # -- No file uploaded: show model info --------------------------------
    section_header(
        "Model Information",
        "Feature importance ranking of the trained fraud detection model",
    )

    fi_df = get_feature_importance_df()
    fig = px.bar(
        fi_df,
        x="Importance",
        y="DisplayName",
        orientation="h",
        color_discrete_sequence=[COLORS["info"]],
        text=fi_df["Importance"].apply(lambda x: f"{x:.1%}"),
    )
    layout = chart_layout()
    layout["yaxis"] = dict(autorange="reversed", gridcolor="#1e293b", zerolinecolor="#1e293b")
    layout["xaxis"]["title"] = "Relative Importance"
    fig.update_layout(**layout, title="Feature Importance Ranking")
    fig.update_traces(
        textposition="outside",
        textfont=dict(color="#94a3b8", size=11),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

    section_header(
        "Required CSV Format",
        "Your file must include the following columns",
    )

    st.markdown(
        """
| Column | Description | Example |
|--------|-------------|---------|
| step | Time period of the transaction (integer) | 1 |
| type | Transaction type | TRANSFER, CASH_OUT, PAYMENT |
| amount | Transaction amount | 181.00 |
| oldbalanceOrg | Sender balance before transaction | 181.00 |
| newbalanceOrig | Sender balance after transaction | 0.00 |
| oldbalanceDest | Receiver balance before transaction | 0.00 |
| newbalanceDest | Receiver balance after transaction | 181.00 |
        """
    )
