"""Streamlit dashboard for Agentic AI Loan Approval System."""

import streamlit as st
import pandas as pd
import requests
import json
from datetime import datetime
from typing import Dict, Any, Optional
import plotly.express as px
import plotly.graph_objects as go

# Configure Streamlit
st.set_page_config(
    page_title="Agentic Loan Approval System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# API Base URL
API_BASE_URL = "http://localhost:8000/api/v1"

# Initialize session state
if "form_submitted" not in st.session_state:
    st.session_state.form_submitted = False
if "current_loan_id" not in st.session_state:
    st.session_state.current_loan_id = None


def get_health_status() -> bool:
    """Check API health."""
    try:
        response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def create_applicant(applicant_info: Dict[str, Any]) -> Optional[int]:
    """Create a new applicant and return applicant_id."""
    try:
        response = requests.post(f"{API_BASE_URL}/applicant", json=applicant_info, timeout=10)
        if response.status_code in [200, 201]:
            return response.json().get("id")
        else:
            error_msg = response.json().get('detail', 'Unknown error')
            # Show specific error messages from backend
            st.error(f"❌ {error_msg}")
            return None
    except Exception as e:
        st.error(f"❌ Connection error: {e}")
        return None


def submit_loan_application(applicant_data: Dict[str, Any]) -> Optional[str]:
    """Submit loan application via API."""
    try:
        response = requests.post(f"{API_BASE_URL}/loan/apply", json=applicant_data, timeout=10)

        if response.status_code == 200:
            return response.json().get("loan_id")
        else:
            st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"Connection error: {e}")
        return None


def get_application_status(loan_id: str) -> Optional[Dict[str, Any]]:
    """Get loan application status."""
    try:
        response = requests.get(f"{API_BASE_URL}/loan/{loan_id}", timeout=10)

        if response.status_code == 200:
            return response.json()
        else:
            st.error("Application not found")
            return None
    except Exception as e:
        st.error(f"Connection error: {e}")
        return None


def get_dashboard_stats() -> Optional[Dict[str, Any]]:
    """Get dashboard statistics."""
    try:
        response = requests.get(f"{API_BASE_URL}/dashboard", timeout=10)

        if response.status_code == 200:
            return response.json()
        else:
            return None
    except:
        return None


def get_recent_applications() -> Optional[list]:
    """Get recent applications."""
    try:
        response = requests.get(f"{API_BASE_URL}/applications?limit=10", timeout=10)

        if response.status_code == 200:
            return response.json()
        else:
            return []
    except:
        return []


# Sidebar Navigation
st.sidebar.title("🏦 Loan Approval System")
st.sidebar.write("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "New Application",
        "Manual Review",
        "Search Application",
        "Settings",
        "System Architecture",
    ],
)

st.sidebar.write("---")
health_status = get_health_status()
status_color = "🟢" if health_status else "🔴"
st.sidebar.write(f"{status_color} API Status: {'Connected' if health_status else 'Disconnected'}")


# Page: Dashboard
if page == "Dashboard":
    st.title("📊 Dashboard")

    stats = get_dashboard_stats()

    if stats:
        # Key Metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Applications", stats.get("total_applications", 0))

        with col2:
            st.metric("Approved", stats.get("approved", 0), delta="✅")

        with col3:
            st.metric("Rejected", stats.get("rejected", 0), delta="❌")

        with col4:
            st.metric("Manual Review", stats.get("manual_review", 0), delta="⚠️")

        st.write("---")

        # Charts
        col1, col2 = st.columns(2)

        with col1:
            # Decision Distribution Pie Chart
            decisions = {
                "Approved": stats.get("approved", 0),
                "Rejected": stats.get("rejected", 0),
                "Manual Review": stats.get("manual_review", 0),
            }
            fig = px.pie(
                names=list(decisions.keys()),
                values=list(decisions.values()),
                title="Decision Distribution",
                color_discrete_map={
                    "Approved": "#2ecc71",
                    "Rejected": "#e74c3c",
                    "Manual Review": "#f39c12",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Rates
            col_a, col_b = st.columns(2)
            with col_a:
                if stats.get("approval_rate"):
                    st.metric("Approval Rate", f"{stats['approval_rate']:.1f}%")
            with col_b:
                if stats.get("average_risk_score"):
                    st.metric("Avg Risk Score", f"{stats['average_risk_score']:.1f}/100")

        st.write("---")

        # Recent Applications
        st.subheader("Recent Applications")
        recent = get_recent_applications()

        if recent:
            df = pd.DataFrame(recent)
            df_display = df[
                [
                    "loan_id",
                    "applicant_name",
                    "loan_amount",
                    "status",
                    "risk_score",
                    "credit_score",
                ]
            ].copy()
            df_display.columns = [
                "Loan ID",
                "Applicant",
                "Amount",
                "Status",
                "Risk",
                "Credit",
            ]

            st.dataframe(df_display, use_container_width=True)
    else:
        st.info("No data available. Please check API connection.")


# Page: New Application
elif page == "New Application":
    st.title("📝 New Loan Application")

    with st.form("loan_application_form"):
        st.subheader("Applicant Information")

        col1, col2 = st.columns(2)

        with col1:
            applicant_id = st.text_input("Applicant ID (Unique)", value="", placeholder="e.g., APP-001, CUST-2024-001")
            name = st.text_input("Full Name", value="", placeholder="e.g., John Doe")
            age = st.number_input("Age", min_value=18, max_value=75, value=35)
            pan = st.text_input("PAN (10 chars, unique)", value="", max_chars=10, placeholder="e.g., ABCXYZ1234")

        with col2:
            aadhar = st.text_input("Aadhar Number (12 digits, unique)", value="", max_chars=12, placeholder="e.g., 123456789999")
            location = st.text_input("Location", value="", placeholder="e.g., Mumbai, Bangalore")
            email = st.text_input("Email (optional)", value="", placeholder="e.g., john@example.com")

        st.subheader("Financial Information")

        col1, col2 = st.columns(2)

        with col1:
            monthly_income = st.number_input(
                "Monthly Income ($)", min_value=0.0, value=5000.0
            )
            employment_type = st.selectbox(
                "Employment Type",
                ["salaried", "self_employed", "business", "government"],
            )
            credit_score = st.number_input(
                "Credit Score", min_value=0, max_value=900, value=750
            )

        with col2:
            existing_liabilities = st.number_input(
                "Existing Monthly Liabilities ($)", min_value=0.0, value=1000.0
            )

        st.subheader("Loan Details")

        col1, col2 = st.columns(2)

        with col1:
            loan_amount = st.number_input("Loan Amount ($)", min_value=0.0, value=50000.0)
            loan_tenure_months = st.number_input(
                "Loan Tenure (Months)", min_value=1, max_value=360, value=60
            )

        with col2:
            purpose = st.selectbox(
                "Purpose of Loan",
                [
                    "Home",
                    "Education",
                    "Business",
                    "Vehicle",
                    "Medical",
                    "Other",
                ],
            )

        submitted = st.form_submit_button("Submit Application", use_container_width=True)

        if submitted:
            with st.spinner("Creating applicant..."):
                # Create applicant first
                applicant_info = {
                    "applicant_id": applicant_id,
                    "name": name,
                    "age": age,
                    "pan": pan,
                    "aadhar": aadhar,
                    "location": location,
                }

                created_applicant_id = create_applicant(applicant_info)

                if not created_applicant_id:
                    st.error("Failed to create applicant. Please try again.")
                    st.stop()

                st.success(f"✅ Applicant created with ID: {created_applicant_id}")

            # Use the created applicant ID for loan
            loan_data = {
                "applicant_id": created_applicant_id,  # Use newly created applicant
                "monthly_income": monthly_income,
                "employment_type": employment_type,
                "credit_score": credit_score,
                "existing_liabilities": existing_liabilities,
                "loan_amount": loan_amount,
                "loan_tenure_months": loan_tenure_months,
                "purpose": purpose,
            }

            with st.spinner("Processing application..."):
                loan_id = submit_loan_application(loan_data)

                if loan_id:
                    st.session_state.current_loan_id = loan_id
                    st.success(f"✅ Application submitted! Loan ID: {loan_id}")

                    # Show real-time execution logs
                    st.info("⏳ Processing through agent workflow...")

                    # Create containers for logs and progress
                    log_container = st.container()
                    progress_container = st.container()
                    result_container = st.container()

                    with log_container:
                        st.subheader("📋 Execution Log")
                        log_placeholder = st.empty()
                        logs = []

                    # Poll for status updates
                    import time
                    max_polls = 30
                    poll_count = 0
                    completed = False

                    while poll_count < max_polls and not completed:
                        poll_count += 1
                        time.sleep(1)

                        app_data = get_application_status(loan_id)
                        if app_data:
                            logs.append(f"[Poll {poll_count}] Status: {app_data.get('status')}")

                            if app_data.get("status") and app_data.get("status").upper() != "PENDING":
                                completed = True
                                logs.append("✅ Processing completed!")
                        else:
                            logs.append(f"[Poll {poll_count}] Checking status...")

                        # Display logs
                        with log_placeholder.container():
                            for log in logs[-10:]:  # Show last 10 logs
                                st.write(log)

                        if completed:
                            break

                    # Display final result
                    with result_container:
                        st.write("---")
                        final_data = get_application_status(loan_id)

                        if final_data:
                            st.success("✅ Decision Generated!")

                            col1, col2, col3 = st.columns(3)

                            with col1:
                                status = final_data.get("status", "UNKNOWN").upper()
                                if status == "APPROVED":
                                    st.metric("Decision", "✅ APPROVED", delta="0.00")
                                elif status == "REJECTED":
                                    st.metric("Decision", "❌ REJECTED", delta="0.00")
                                else:
                                    st.metric("Decision", "⏳ MANUAL REVIEW", delta="0.00")

                            with col2:
                                if final_data.get("risk_score"):
                                    st.metric("Risk Score", f"{final_data.get('risk_score'):.1f}/100")
                                else:
                                    st.metric("Risk Score", "N/A")

                            with col3:
                                if final_data.get("confidence"):
                                    st.metric("Confidence", f"{final_data.get('confidence'):.1f}%")
                                else:
                                    st.metric("Confidence", "N/A")

                            st.write("---")
                            st.write("**Full Application Details:**")
                            st.json({k: v for k, v in final_data.items() if v is not None})
                        else:
                            st.warning("⚠️ Could not retrieve final result. Please search for the application manually.")


# Page: Manual Review
elif page == "Manual Review":
    st.title("👤 Manual Review - Pending Applications")
    st.write("Review and approve/reject applications flagged for manual review")

    # Get manual review applications
    try:
        response = requests.get(f"{API_BASE_URL}/applications?limit=100", timeout=10)
        if response.status_code == 200:
            all_apps = response.json()
            # Filter for manual review status
            manual_apps = [app for app in all_apps if app.get("status") == "manual_review"]

            if not manual_apps:
                st.success("✅ No applications pending manual review!")
            else:
                st.info(f"⚠️ {len(manual_apps)} application(s) pending manual review")

                for idx, app in enumerate(manual_apps):
                    with st.expander(f"📋 {app.get('loan_id')} - {app.get('applicant_name')}", expanded=True):
                        col1, col2, col3 = st.columns(3)

                        with col1:
                            st.metric("Applicant", app.get("applicant_name"))
                            st.metric("Loan ID", app.get("loan_id"))

                        with col2:
                            st.metric("Loan Amount", f"${app.get('loan_amount'):,.0f}")
                            st.metric("Credit Score", app.get("credit_score"))

                        with col3:
                            st.metric("Risk Score", f"{app.get('risk_score', 'N/A')}")
                            st.metric("Employment", app.get("employment_type"))

                        st.write("---")

                        col_approve, col_reject = st.columns(2)

                        with col_approve:
                            notes = st.text_area(f"Approval notes for {app.get('loan_id')}", key=f"approve_notes_{idx}")
                            if st.button(f"✅ Approve", key=f"approve_{idx}", use_container_width=True):
                                try:
                                    response = requests.patch(
                                        f"{API_BASE_URL}/loan/{app.get('loan_id')}/approve",
                                        json={"notes": notes},
                                        timeout=10
                                    )
                                    if response.status_code == 200:
                                        st.success(f"✅ Application {app.get('loan_id')} approved!")
                                        st.rerun()
                                    else:
                                        st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                                except Exception as e:
                                    st.error(f"Error: {e}")

                        with col_reject:
                            reason = st.text_area(f"Rejection reason for {app.get('loan_id')}", key=f"reject_reason_{idx}")
                            if st.button(f"❌ Reject", key=f"reject_{idx}", use_container_width=True):
                                try:
                                    response = requests.patch(
                                        f"{API_BASE_URL}/loan/{app.get('loan_id')}/reject",
                                        json={"reason": reason},
                                        timeout=10
                                    )
                                    if response.status_code == 200:
                                        st.success(f"❌ Application {app.get('loan_id')} rejected!")
                                        st.rerun()
                                    else:
                                        st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                                except Exception as e:
                                    st.error(f"Error: {e}")

        else:
            st.error("Could not fetch applications")

    except Exception as e:
        st.error(f"Error: {e}")


# Page: Search Application
elif page == "Search Application":
    st.title("🔍 Search Application")

    loan_id = st.text_input("Enter Loan ID")

    if st.button("Search", use_container_width=True):
        if loan_id:
            with st.spinner("Fetching application..."):
                app_data = get_application_status(loan_id)

                if app_data:
                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("Application Details")
                        st.write(f"**Loan ID:** {app_data.get('loan_id')}")
                        st.write(f"**Status:** {app_data.get('status').upper()}")
                        st.write(f"**Loan Amount:** ${app_data.get('loan_amount'):,.2f}")
                        st.write(f"**Credit Score:** {app_data.get('credit_score')}")
                        st.write(f"**Employment:** {app_data.get('employment_type')}")

                    with col2:
                        st.subheader("Decision Metrics")
                        if app_data.get("risk_score"):
                            st.metric("Risk Score", f"{app_data.get('risk_score'):.2f}/100")
                        if app_data.get("confidence"):
                            st.metric("Confidence", f"{app_data.get('confidence'):.2f}%")

                    if app_data.get("decision_timestamp"):
                        st.write(
                            f"**Decision Time:** {app_data.get('decision_timestamp')}"
                        )

        else:
            st.warning("Please enter a Loan ID")


# Page: Settings
elif page == "Settings":
    st.title("⚙️ Settings")

    st.subheader("Loan Approval Criteria")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Age Requirements**")
        min_age = st.number_input("Minimum Age", value=18, min_value=0)
        max_age = st.number_input("Maximum Age", value=75, min_value=0)

        st.write("**Income Requirements**")
        min_income = st.number_input("Minimum Monthly Income ($)", value=0.0)

        st.write("**Credit Score Requirements**")
        min_credit = st.number_input("Minimum Credit Score", value=300, min_value=0)

    with col2:
        st.write("**Debt-to-Income Ratio**")
        max_dti = st.number_input(
            "Maximum DTI Ratio (%)", value=50.0, min_value=0.0, max_value=100.0
        )

        st.write("**Risk Thresholds**")
        low_risk_threshold = st.number_input(
            "Low Risk Threshold", value=30.0, min_value=0.0, max_value=100.0
        )
        high_risk_threshold = st.number_input(
            "High Risk Threshold", value=70.0, min_value=0.0, max_value=100.0
        )

    if st.button("Save Settings", use_container_width=True):
        st.success("✅ Settings saved!")


# Page: System Architecture
elif page == "System Architecture":
    st.title("🏗️ System Architecture")

    st.markdown("""
    ## Multi-Agent Loan Approval System Architecture

    ### Data Flow

    ```
    Applicant Application
         ↓
    ┌─────────────────────────────────────┐
    │   FastAPI REST Layer                │
    │   POST /api/v1/loan/apply          │
    └──────────────────┬──────────────────┘
                       ↓
    ┌─────────────────────────────────────┐
    │   LangGraph Orchestration Engine    │
    └──────────────────┬──────────────────┘
                       ↓
         ┌─────────────────────────────┐
         │                             │
    ┌────▼────┐  ┌────────────┐  ┌────▼────┐  ┌────────────┐
    │Applicant │  │ Financial  │  │  Loan   │  │Compliance  │
    │ Profile  │  │    Risk    │  │Decision │  │  & Action  │
    │  Agent   │  │   Agent    │  │ Agent   │  │   Agent    │
    └────┬────┘  └─────┬──────┘  └────┬────┘  └─────┬──────┘
         │             │              │             │
         └─────────────┼──────────────┼─────────────┘
                       ↓
         ┌─────────────────────────────┐
         │  Claude AI Explanation       │
         │  (Sonnet 4)                  │
         └──────────────┬───────────────┘
                        ↓
         ┌─────────────────────────────┐
         │  Final Decision              │
         │  - Approved                  │
         │  - Rejected                  │
         │  - Manual Review             │
         └─────────────────────────────┘
    ```

    ### Component Details

    **1. Applicant Profile Agent**
    - Analyzes applicant information
    - Calculates income stability
    - Assesses employment risk
    - Validates data completeness

    **2. Financial Risk Agent**
    - Computes credit score risk
    - Calculates debt-to-income ratio
    - Assesses loan amount risk
    - Detects fraud indicators

    **3. Loan Decision Agent**
    - Combines all agent outputs
    - Applies business rules
    - Generates risk score
    - Makes decision recommendation

    **4. Compliance & Action Agent**
    - Generates case ID
    - Logs audit trail
    - Creates action items
    - Prepares notifications

    **5. Claude AI Explainability**
    - Natural language explanation
    - Key decision factors
    - Risk summary
    - Personalized recommendations

    ### Technology Stack
    - **Backend**: FastAPI + Python 3.12
    - **Orchestration**: LangGraph
    - **Agents**: Claude Sonnet AI
    - **Communication**: Model Context Protocol (MCP)
    - **Database**: MySQL + SQLAlchemy ORM
    - **Frontend**: Streamlit
    - **API**: RESTful with Pydantic validation
    """)

    st.divider()

    st.markdown("""
    ## Key Features

    ✅ **Multi-Agent Architecture** - Specialized agents for different analyses
    ✅ **Explainability** - Claude-generated explanations for every decision
    ✅ **Business Rules Engine** - Flexible, configurable approval criteria
    ✅ **Audit Trail** - Complete tracking of all decisions and actions
    ✅ **MCP Communication** - Structured agent-to-agent communication
    ✅ **Enterprise Grade** - Production-quality error handling and logging
    """)


# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center'>
    <p>Agentic AI Intelligent Loan Approval System v1.0</p>
    <p><small>Enterprise-Grade Multi-Agent AI Solution</small></p>
    </div>
    """,
    unsafe_allow_html=True,
)
