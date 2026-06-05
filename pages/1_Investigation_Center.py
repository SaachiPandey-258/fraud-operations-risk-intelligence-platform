"""
Investigation Center -- The primary analyst workspace.

Answers: "Which transactions need attention?"

Provides transaction search with filters, risk scoring, explainability
("why was this flagged?"), full transaction details, and case management
with status tracking and analyst notes.
"""

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Investigation Center", layout="wide")

from src.styles import (
    apply_theme,
    metric_card,
    section_header,
    status_badge,
    risk_badge,
    format_currency,
)
from src.database import search_transactions, get_transaction_details
from src.model_engine import score_transaction, explain_transaction
from src.case_manager import (
    create_case,
    update_case_status,
    add_case_note,
    get_all_cases,
    get_case_stats,
    get_case_for_transaction,
)
from config import CASE_STATUSES, COLORS

apply_theme()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="platform-header">'
    '<div class="platform-title">Investigation Center</div>'
    '<div class="platform-subtitle">'
    "Search, investigate, and manage fraud cases"
    "</div></div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_search, tab_cases = st.tabs(["Search & Investigate", "Active Cases"])

# =========================================================================
# TAB 1 -- Search & Investigate
# =========================================================================
with tab_search:

    section_header(
        "Transaction Search",
        "Filter transactions and select one for detailed investigation",
    )

    # -- Filters ----------------------------------------------------------
    f1, f2, f3, f4, f5 = st.columns([2, 2, 2, 1, 1])

    with f1:
        type_filter = st.selectbox(
            "Transaction Type",
            ["All", "CASH_OUT", "TRANSFER", "PAYMENT", "CASH_IN", "DEBIT"],
        )
    with f2:
        min_amount = st.number_input(
            "Minimum Amount ($)", value=0, step=10000, min_value=0
        )
    with f3:
        max_amount = st.number_input(
            "Maximum Amount ($)", value=10_000_000, step=100_000, min_value=0
        )
    with f4:
        fraud_only = st.checkbox("Fraud Only", value=True)
    with f5:
        limit = st.select_slider("Results", options=[25, 50, 100, 200], value=50)

    # -- Execute search ---------------------------------------------------
    results = search_transactions(
        type_filter=type_filter if type_filter != "All" else None,
        min_amount=min_amount,
        max_amount=max_amount if max_amount > 0 else None,
        fraud_only=fraud_only,
        limit=limit,
    )

    if results.empty:
        st.info("No transactions match the current filters. Adjust your criteria.")
        st.stop()

    # -- Results table ----------------------------------------------------
    section_header(
        f"Search Results  --  {len(results)} transactions",
        "Select a transaction below for detailed investigation",
    )

    display = results.copy()
    display["Amount"] = display["amount"].apply(lambda x: f"${x:,.0f}")

    st.dataframe(
        display[
            [
                "nameOrig",
                "type",
                "Amount",
                "step",
                "oldbalanceOrg",
                "newbalanceOrig",
                "isFraud",
            ]
        ].rename(
            columns={
                "nameOrig": "Transaction ID",
                "type": "Type",
                "step": "Period",
                "oldbalanceOrg": "Sender Balance (Before)",
                "newbalanceOrig": "Sender Balance (After)",
                "isFraud": "Fraud Flag",
            }
        ),
        use_container_width=True,
        hide_index=True,
        height=280,
    )

    # =====================================================================
    # Transaction Investigation Panel
    # =====================================================================
    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)
    section_header(
        "Transaction Investigation",
        "Select a transaction for risk analysis and case management",
    )

    selected_tx = st.selectbox(
        "Select Transaction ID",
        options=results["nameOrig"].tolist(),
        index=0,
        label_visibility="collapsed",
    )

    if not selected_tx:
        st.stop()

    tx_details = get_transaction_details(selected_tx)
    if tx_details.empty:
        st.error("Transaction not found in the database.")
        st.stop()

    tx = tx_details.iloc[0]
    tx_dict = tx.to_dict()

    # -- Score & explain --------------------------------------------------
    with st.spinner("Analyzing transaction..."):
        score_result = score_transaction(tx_dict)
        explanations = explain_transaction(tx_dict)

    risk_score = score_result["risk_score"]
    risk_tier = score_result["risk_tier"]

    # -- Two-column detail view -------------------------------------------
    col_left, col_right = st.columns(2)

    # -- LEFT: Transaction details ----------------------------------------
    with col_left:
        st.markdown(
            '<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;'
            'margin-bottom:10px">Transaction Details</div>',
            unsafe_allow_html=True,
        )

        sender_delta = tx["oldbalanceOrg"] - tx["newbalanceOrig"]
        receiver_delta = tx["newbalanceDest"] - tx["oldbalanceDest"]

        st.markdown(
            f"""
            <div class="detail-card">
                <div class="detail-row">
                    <span class="detail-label">Transaction ID</span>
                    <span class="detail-value">{tx['nameOrig']}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Type</span>
                    <span class="detail-value">{tx['type']}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Amount</span>
                    <span class="detail-value">${tx['amount']:,.0f}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Time Period</span>
                    <span class="detail-value">Step {int(tx['step'])}</span>
                </div>
                <div class="detail-row" style="padding-top:14px">
                    <span class="detail-label" style="font-weight:600;color:#e2e8f0">
                        Sender
                    </span>
                    <span class="detail-value">{tx['nameOrig']}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Balance Before</span>
                    <span class="detail-value">${tx['oldbalanceOrg']:,.0f}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Balance After</span>
                    <span class="detail-value">${tx['newbalanceOrig']:,.0f}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Balance Change</span>
                    <span class="detail-value" style="color:#ef4444">
                        -${sender_delta:,.0f}
                    </span>
                </div>
                <div class="detail-row" style="padding-top:14px">
                    <span class="detail-label" style="font-weight:600;color:#e2e8f0">
                        Receiver
                    </span>
                    <span class="detail-value">{tx['nameDest']}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Balance Before</span>
                    <span class="detail-value">${tx['oldbalanceDest']:,.0f}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Balance After</span>
                    <span class="detail-value">${tx['newbalanceDest']:,.0f}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Balance Change</span>
                    <span class="detail-value" style="color:#22c55e">
                        +${receiver_delta:,.0f}
                    </span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # -- RIGHT: Risk analysis ---------------------------------------------
    with col_right:
        st.markdown(
            '<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;'
            'margin-bottom:10px">Risk Analysis</div>',
            unsafe_allow_html=True,
        )

        tier_color = {
            "CRITICAL": COLORS["critical"],
            "HIGH": COLORS["high"],
            "MEDIUM": COLORS["medium"],
            "LOW": COLORS["low"],
        }.get(risk_tier, COLORS["neutral"])

        st.markdown(
            f"""
            <div class="detail-card" style="margin-bottom:16px">
                <div class="metric-label">RISK ASSESSMENT</div>
                <div style="display:flex;align-items:center;gap:12px;margin-top:8px">
                    <div class="metric-value">{risk_score:.0f}/100</div>
                    {risk_badge(risk_score)}
                </div>
                <div style="margin-top:14px">
                    <div class="risk-bar-track">
                        <div class="risk-bar-fill"
                             style="width:{min(risk_score, 100)}%;
                                    background-color:{tier_color}">
                        </div>
                    </div>
                </div>
                <div class="metric-subtitle" style="margin-top:10px">
                    Model confidence: {risk_score:.1f}% probability of fraud
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # -- Why was this flagged? ----------------------------------------
        st.markdown(
            '<div style="font-size:0.9rem;font-weight:600;color:#f1f5f9;'
            'margin-bottom:8px">Why Was This Flagged?</div>',
            unsafe_allow_html=True,
        )

        for exp in explanations:
            imp = exp["importance"]
            if imp >= 20:
                bar_color = COLORS["critical"]
            elif imp >= 10:
                bar_color = COLORS["high"]
            else:
                bar_color = COLORS["info"]

            bar_width = min(imp * 2.5, 100)

            st.markdown(
                f"""
                <div class="risk-factor">
                    <div class="risk-factor-name">
                        {exp['display_name']}
                        <span style="color:#64748b;font-weight:400">
                            &nbsp;&middot;&nbsp;{imp}% importance
                        </span>
                    </div>
                    <div class="risk-factor-desc">{exp['explanation']}</div>
                    <div class="risk-bar-track">
                        <div class="risk-bar-fill"
                             style="width:{bar_width}%;
                                    background-color:{bar_color}">
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # =====================================================================
    # Case Management
    # =====================================================================
    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)
    section_header(
        "Case Management",
        "Track investigation status and record analyst findings",
    )

    existing_case = get_case_for_transaction(selected_tx)

    if existing_case is None:
        cm1, cm2 = st.columns([1, 3])
        with cm1:
            if st.button("Open New Case", key="btn_create_case", use_container_width=True):
                case_id = create_case(selected_tx, risk_score)
                st.success(f"Case #{case_id} created for {selected_tx}")
                st.rerun()
        with cm2:
            st.markdown(
                '<div style="color:#64748b;font-size:0.82rem;padding-top:10px">'
                "No existing case for this transaction. "
                "Open a case to begin tracking the investigation."
                "</div>",
                unsafe_allow_html=True,
            )
    else:
        case_id = existing_case["case_id"]
        current_status = existing_case["status"]

        st.markdown(
            f'<div style="margin-bottom:12px">'
            f'<span style="font-size:0.95rem;font-weight:600;color:#f1f5f9">'
            f"Case #{case_id}</span>"
            f"&nbsp;&nbsp;{status_badge(current_status)}"
            f"&nbsp;&nbsp;"
            f'<span style="font-size:0.75rem;color:#64748b">'
            f"Created: {existing_case.get('created_at', 'N/A')}"
            f"&nbsp;&middot;&nbsp;"
            f"Updated: {existing_case.get('updated_at', 'N/A')}"
            f"</span></div>",
            unsafe_allow_html=True,
        )

        cm_col1, cm_col2 = st.columns(2)

        with cm_col1:
            new_status = st.selectbox(
                "Update Status",
                options=CASE_STATUSES,
                index=CASE_STATUSES.index(current_status)
                if current_status in CASE_STATUSES
                else 0,
                key="sel_case_status",
            )
            if st.button(
                "Update Status",
                key="btn_update_status",
                use_container_width=True,
            ):
                update_case_status(case_id, new_status)
                st.success(f"Status updated to {new_status}")
                st.rerun()

        with cm_col2:
            note_text = st.text_area(
                "Add Investigation Note",
                key="txt_case_note",
                height=100,
                placeholder="Record findings, actions taken, or escalation rationale...",
            )
            if st.button(
                "Add Note", key="btn_add_note", use_container_width=True
            ):
                if note_text.strip():
                    add_case_note(case_id, note_text.strip())
                    st.success("Note added to case record")
                    st.rerun()
                else:
                    st.warning("Please enter a note before submitting.")

        # Display notes history
        notes = existing_case.get("notes", "")
        if notes and notes.strip():
            st.markdown(
                '<div style="font-size:0.85rem;font-weight:600;color:#f1f5f9;'
                'margin-top:16px;margin-bottom:8px">Investigation Notes</div>',
                unsafe_allow_html=True,
            )
            for line in notes.strip().split("\n"):
                line = line.strip()
                if line:
                    st.markdown(
                        f'<div style="font-size:0.8rem;color:#94a3b8;'
                        f'padding:4px 0;border-bottom:1px solid #1e293b">'
                        f"{line}</div>",
                        unsafe_allow_html=True,
                    )

# =========================================================================
# TAB 2 -- Active Cases
# =========================================================================
with tab_cases:

    section_header(
        "Case Management Overview",
        "Monitor and manage all investigation cases across the platform",
    )

    case_stats = get_case_stats()

    cs1, cs2, cs3, cs4, cs5 = st.columns(5)
    with cs1:
        metric_card("Open", str(case_stats["OPEN"]), color="info")
    with cs2:
        metric_card("Investigating", str(case_stats["INVESTIGATING"]), color="high")
    with cs3:
        metric_card("Escalated", str(case_stats["ESCALATED"]), color="critical")
    with cs4:
        metric_card("Resolved", str(case_stats["RESOLVED"]), color="low")
    with cs5:
        metric_card("False Positive", str(case_stats["FALSE_POSITIVE"]), color="neutral")

    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

    filter_col, _ = st.columns([1, 3])
    with filter_col:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All"] + CASE_STATUSES,
            key="sel_filter_cases",
        )

    cases_df = get_all_cases(
        status_filter if status_filter != "All" else None
    )

    if cases_df.empty:
        st.info(
            "No cases found. Open cases from the Search & Investigate tab "
            "to begin tracking investigations."
        )
    else:
        st.dataframe(
            cases_df.rename(
                columns={
                    "case_id": "Case ID",
                    "name_orig": "Transaction ID",
                    "status": "Status",
                    "risk_score": "Risk Score",
                    "notes": "Notes",
                    "created_at": "Created",
                    "updated_at": "Updated",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )
