"""LangGraph state definitions for loan approval workflow."""

from typing import Any, Dict, List, Optional, Annotated
from typing_extensions import TypedDict
from operator import add


class LoanApplicationState(TypedDict, total=False):
    """State for loan application workflow.

    This TypedDict defines all state variables that flow through the LangGraph.
    Annotated fields with `add` reducer can be updated by parallel nodes.
    """

    # Input data
    loan_id: str
    applicant_id: int
    monthly_income: float
    employment_type: str
    credit_score: int
    existing_liabilities: float
    loan_amount: float
    loan_tenure_months: int
    purpose: str

    # Agent results (non-parallel, single assignment per node)
    applicant_profile: Dict[str, Any]
    financial_risk: Dict[str, Any]
    loan_decision: Dict[str, Any]
    compliance: Dict[str, Any]

    # Claude analysis
    claude_explanation: str

    # Final results
    final_decision: str
    risk_score: float
    confidence: float

    # Tracking - use Annotated with add reducer for parallel node updates
    logs: Annotated[List[Dict[str, Any]], add]
    agent_executions: Annotated[List[Dict[str, Any]], add]
    errors: Annotated[List[str], add]
    start_time: Optional[str]
    end_time: Optional[str]
