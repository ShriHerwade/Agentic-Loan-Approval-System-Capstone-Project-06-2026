"""LangGraph workflow builder for loan approval system."""

from langgraph.graph import StateGraph
from app.langgraph.state import LoanApplicationState
from app.langgraph.nodes import (
    receive_application_node,
    applicant_profile_node,
    financial_risk_node,
    loan_decision_node,
    claude_explanation_node,
    compliance_node,
    return_result_node,
)
import logging

logger = logging.getLogger(__name__)


def build_loan_approval_graph() -> StateGraph:
    """Build the LangGraph workflow for loan approval.

    Graph flow:
    1. receive_application (entry)
    2. applicant_profile (parallel capable)
    3. financial_risk (parallel capable)
    4. loan_decision
    5. claude_explanation
    6. compliance
    7. return_result (exit)

    Returns:
        Compiled StateGraph
    """
    graph = StateGraph(LoanApplicationState)

    # Add nodes
    graph.add_node("receive_application", receive_application_node)
    graph.add_node("applicant_profile", applicant_profile_node)
    graph.add_node("financial_risk", financial_risk_node)
    graph.add_node("loan_decision", loan_decision_node)
    graph.add_node("claude_explanation", claude_explanation_node)
    graph.add_node("compliance", compliance_node)
    graph.add_node("return_result", return_result_node)

    # Add edges (define workflow order)
    graph.add_edge("receive_application", "applicant_profile")
    graph.add_edge("receive_application", "financial_risk")
    graph.add_edge("applicant_profile", "loan_decision")
    graph.add_edge("financial_risk", "loan_decision")
    graph.add_edge("loan_decision", "claude_explanation")
    graph.add_edge("claude_explanation", "compliance")
    graph.add_edge("compliance", "return_result")

    # Set entry point
    graph.set_entry_point("receive_application")

    # Set finish point
    graph.set_finish_point("return_result")

    logger.info("Loan approval graph built successfully")

    return graph.compile()


# Global compiled graph
_compiled_graph = None


def get_loan_approval_graph():
    """Get or create compiled loan approval graph."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_loan_approval_graph()
    return _compiled_graph
