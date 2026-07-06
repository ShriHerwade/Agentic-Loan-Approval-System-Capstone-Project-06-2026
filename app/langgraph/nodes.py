"""Node implementations for LangGraph workflow."""

from typing import Any, Dict
from datetime import datetime
from app.langgraph.state import LoanApplicationState
from app.agents.applicant_profile_agent import ApplicantProfileAgent
from app.agents.financial_risk_agent import FinancialRiskAgent
from app.agents.loan_decision_agent import LoanDecisionAgent
from app.agents.compliance_agent import ComplianceAgent
from app.services.claude_client import get_claude_client
import logging
import time

logger = logging.getLogger(__name__)


def receive_application_node(state: LoanApplicationState) -> LoanApplicationState:
    """Entry node - receive and validate application.

    Args:
        state: Current workflow state

    Returns:
        Updated state
    """
    logger.info(f"Receiving loan application: {state.get('loan_id')}")

    return {
        "logs": [
            {
                "timestamp": datetime.utcnow().isoformat(),
                "message": f"Application received: {state.get('loan_id')}",
            }
        ],
        "agent_executions": [],
        "errors": [],
        "start_time": datetime.utcnow().isoformat(),
    }


def applicant_profile_node(state: LoanApplicationState) -> LoanApplicationState:
    """Applicant Profile Agent node.

    Args:
        state: Current workflow state

    Returns:
        Updated state with agent results
    """
    logger.info("Running Applicant Profile Agent")
    start_time = time.time()

    try:
        agent = ApplicantProfileAgent()

        # Prepare input data
        agent_input = {
            "applicant_id": state.get("applicant_id"),
            "employment_type": state.get("employment_type"),
            "credit_score": state.get("credit_score"),
            "monthly_income": state.get("monthly_income"),
            "loan_amount": state.get("loan_amount"),
            "loan_tenure_months": state.get("loan_tenure_months"),
        }

        result = agent.analyze(agent_input)

        duration = time.time() - start_time

        errors = []
        if "error" in result:
            logger.error(f"Applicant Profile Agent error: {result['error']}")
            errors.append(f"Applicant Profile Agent: {result['error']}")

        applicant_profile = {"error": result["error"]} if "error" in result else result

        agent.cleanup()

        return {
            "applicant_profile": applicant_profile,
            "agent_executions": [
                {
                    "agent_name": "Applicant Profile Agent",
                    "status": "completed" if "error" not in result else "failed",
                    "duration_seconds": duration,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [
                {
                    "timestamp": datetime.utcnow().isoformat(),
                    "message": f"Applicant Profile Agent completed in {duration:.2f}s",
                }
            ],
            "errors": errors,
        }

    except Exception as e:
        logger.error(f"Applicant Profile Agent exception: {e}")
        return {
            "errors": [f"Applicant Profile Agent exception: {e}"],
            "agent_executions": [
                {
                    "agent_name": "Applicant Profile Agent",
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [],
            "applicant_profile": {"error": str(e)},
        }


def financial_risk_node(state: LoanApplicationState) -> LoanApplicationState:
    """Financial Risk Agent node.

    Args:
        state: Current workflow state

    Returns:
        Updated state with agent results
    """
    logger.info("Running Financial Risk Agent")
    start_time = time.time()

    try:
        agent = FinancialRiskAgent()

        agent_input = {
            "credit_score": state.get("credit_score"),
            "employment_type": state.get("employment_type"),
            "monthly_income": state.get("monthly_income"),
            "existing_liabilities": state.get("existing_liabilities", 0),
            "loan_amount": state.get("loan_amount"),
            "loan_tenure_months": state.get("loan_tenure_months"),
        }

        result = agent.analyze(agent_input)

        duration = time.time() - start_time

        errors = []
        if "error" in result:
            logger.error(f"Financial Risk Agent error: {result['error']}")
            errors.append(f"Financial Risk Agent: {result['error']}")

        financial_risk = {"error": result["error"]} if "error" in result else result

        agent.cleanup()

        return {
            "financial_risk": financial_risk,
            "agent_executions": [
                {
                    "agent_name": "Financial Risk Agent",
                    "status": "completed" if "error" not in result else "failed",
                    "duration_seconds": duration,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [
                {
                    "timestamp": datetime.utcnow().isoformat(),
                    "message": f"Financial Risk Agent completed in {duration:.2f}s",
                }
            ],
            "errors": errors,
        }

    except Exception as e:
        logger.error(f"Financial Risk Agent exception: {e}")
        return {
            "errors": [f"Financial Risk Agent exception: {e}"],
            "agent_executions": [
                {
                    "agent_name": "Financial Risk Agent",
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [],
            "financial_risk": {"error": str(e)},
        }


def loan_decision_node(state: LoanApplicationState) -> LoanApplicationState:
    """Loan Decision Agent node.

    Args:
        state: Current workflow state

    Returns:
        Updated state with decision
    """
    logger.info("Running Loan Decision Agent")
    start_time = time.time()

    try:
        agent = LoanDecisionAgent()

        loan_data = {
            key: state.get(key)
            for key in [
                "monthly_income",
                "employment_type",
                "credit_score",
                "existing_liabilities",
                "loan_amount",
                "loan_tenure_months",
                "purpose",
            ]
        }

        agent_results = {
            "applicant_profile": state.get("applicant_profile", {}),
            "financial_risk": state.get("financial_risk", {}),
        }

        result = agent.decide(loan_data, agent_results)

        final_decision = "manual_review"
        risk_score = 0
        confidence = 0
        errors = []

        if "error" in result:
            logger.error(f"Loan Decision Agent error: {result['error']}")
            errors.append(f"Loan Decision Agent: {result['error']}")
            loan_decision = {"error": result["error"]}
        else:
            loan_decision = result
            final_decision = result.get("decision", "manual_review")
            risk_score = result.get("risk_score", 0)
            confidence = result.get("confidence", 0)

        duration = time.time() - start_time

        agent.cleanup()

        return {
            "loan_decision": loan_decision,
            "final_decision": final_decision,
            "risk_score": risk_score,
            "confidence": confidence,
            "agent_executions": [
                {
                    "agent_name": "Loan Decision Agent",
                    "status": "completed" if "error" not in result else "failed",
                    "duration_seconds": duration,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [
                {
                    "timestamp": datetime.utcnow().isoformat(),
                    "message": f"Loan Decision Agent completed: {final_decision}",
                }
            ],
            "errors": errors,
        }

    except Exception as e:
        logger.error(f"Loan Decision Agent exception: {e}")
        return {
            "errors": [f"Loan Decision Agent exception: {e}"],
            "agent_executions": [
                {
                    "agent_name": "Loan Decision Agent",
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [],
            "loan_decision": {"error": str(e)},
        }


def claude_explanation_node(state: LoanApplicationState) -> LoanApplicationState:
    """Generate Claude explanation node.

    Args:
        state: Current workflow state

    Returns:
        Updated state with explanation
    """
    logger.info("Generating Claude explanation")
    start_time = time.time()

    try:
        client = get_claude_client()

        decision_context = {
            "decision": state.get("final_decision", "manual_review"),
            "risk_score": state.get("risk_score", 0),
            "confidence": state.get("confidence", 0),
            "credit_score": state.get("loan_decision", {}).get("decision_factors", {}).get("credit_score", {}),
            "employment": state.get("loan_decision", {}).get("decision_factors", {}).get("employment", {}),
            "debt_to_income": state.get("loan_decision", {}).get("decision_factors", {}).get("debt_to_income", {}),
            "fraud_check": state.get("loan_decision", {}).get("decision_factors", {}).get("fraud_check", {}),
        }

        explanation = client.generate_loan_explanation(decision_context)

        duration = time.time() - start_time

        return {
            "claude_explanation": explanation,
            "logs": [
                {
                    "timestamp": datetime.utcnow().isoformat(),
                    "message": f"Claude explanation generated in {duration:.2f}s",
                }
            ],
            "errors": [],
        }

    except Exception as e:
        logger.error(f"Claude explanation error: {e}")
        return {
            "claude_explanation": f"Error generating explanation: {e}",
            "errors": [f"Claude explanation: {e}"],
            "logs": [],
        }


def compliance_node(state: LoanApplicationState) -> LoanApplicationState:
    """Compliance & Action Agent node.

    Args:
        state: Current workflow state

    Returns:
        Updated state with compliance actions
    """
    logger.info("Running Compliance & Action Agent")
    start_time = time.time()

    try:
        agent = ComplianceAgent()

        loan_data = {
            "id": state.get("applicant_id"),
            "loan_id": state.get("loan_id"),
        }

        decision_data = {
            "decision": state.get("final_decision", "manual_review"),
            "risk_score": state.get("risk_score", 0),
            "confidence": state.get("confidence", 0),
        }

        result = agent.process(loan_data, decision_data)

        duration = time.time() - start_time

        errors = []
        if "error" in result:
            logger.error(f"Compliance Agent error: {result['error']}")
            errors.append(f"Compliance Agent: {result['error']}")

        compliance = {"error": result["error"]} if "error" in result else result

        agent.cleanup()

        return {
            "compliance": compliance,
            "agent_executions": [
                {
                    "agent_name": "Compliance & Action Agent",
                    "status": "completed" if "error" not in result else "failed",
                    "duration_seconds": duration,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [
                {
                    "timestamp": datetime.utcnow().isoformat(),
                    "message": f"Compliance Agent completed in {duration:.2f}s",
                }
            ],
            "errors": errors,
        }

    except Exception as e:
        logger.error(f"Compliance Agent exception: {e}")
        return {
            "errors": [f"Compliance Agent exception: {e}"],
            "agent_executions": [
                {
                    "agent_name": "Compliance & Action Agent",
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ],
            "logs": [],
            "compliance": {"error": str(e)},
        }


def return_result_node(state: LoanApplicationState) -> LoanApplicationState:
    """Exit node - prepare final result.

    Args:
        state: Current workflow state

    Returns:
        Final state
    """
    end_time = datetime.utcnow().isoformat()

    logger.info(
        f"Workflow completed: {state.get('loan_id')} - Decision: {state.get('final_decision')}"
    )

    return {
        "end_time": end_time,
        "logs": [
            {
                "timestamp": end_time,
                "message": f"Workflow completed with decision: {state.get('final_decision')}",
            }
        ],
        "errors": [],
    }
