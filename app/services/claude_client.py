"""Claude AI client for generating explanations via Bedrock API."""

from typing import Optional, Dict, Any
import requests
import json
from app.config import settings
import logging
import os
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv(override=True)


class ClaudeClient:
    """Client for interacting with Claude AI via Bedrock API."""

    def __init__(self):
        """Initialize Claude client with Bedrock API."""
        self.api_key = os.getenv("ANTHROPIC_API_KEY") or settings.anthropic_api_key
        self.endpoint = os.getenv("END_POINT", "https://llmgw-wp.tekstac.com") + "/v1/messages"
        self.model = os.getenv("MODEL_NAME", settings.model_name)

        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set in environment")

        self.headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        logger.info(f"Claude Bedrock Client initialized")
        logger.info(f"Endpoint: {self.endpoint}")
        logger.info(f"Model: {self.model}")

    def _make_request(self, prompt: str, max_tokens: int = 1024) -> str:
        """Make API request to Bedrock Claude endpoint.

        Args:
            prompt: The prompt to send
            max_tokens: Maximum tokens in response

        Returns:
            Response text from Claude
        """
        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": 0.5,
            "system": "You are a professional loan decision analyst.",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }

        try:
            logger.debug(f"Sending request to Bedrock endpoint")
            response = requests.post(self.endpoint, headers=self.headers, json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                reply = result.get("content", [{}])[0].get("text", "")
                logger.info("Successfully received response from Bedrock API")
                return reply
            else:
                error_msg = f"Bedrock API error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)

        except requests.exceptions.Timeout:
            logger.error("Bedrock API request timeout")
            raise
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error to Bedrock API: {e}")
            raise
        except Exception as e:
            logger.error(f"Error making Bedrock API request: {e}")
            raise

    def generate_loan_explanation(self, decision_context: Dict[str, Any]) -> str:
        """Generate natural language explanation for loan decision.

        Args:
            decision_context: Dictionary containing decision factors

        Returns:
            Natural language explanation
        """
        try:
            prompt = self._build_explanation_prompt(decision_context)
            explanation = self._make_request(prompt, max_tokens=1024)
            logger.info("Generated explanation for loan decision")
            return explanation

        except Exception as e:
            logger.error(f"Error generating explanation: {e}")
            # Return fallback explanation
            return "Unable to generate explanation at this time. Please review the decision factors above."

    def analyze_application_risk(self, applicant_data: Dict[str, Any]) -> str:
        """Analyze applicant risk profile.

        Args:
            applicant_data: Applicant information

        Returns:
            Risk analysis summary
        """
        try:
            prompt = self._build_risk_analysis_prompt(applicant_data)
            analysis = self._make_request(prompt, max_tokens=512)
            logger.info("Generated risk analysis")
            return analysis

        except Exception as e:
            logger.error(f"Error analyzing risk: {e}")
            return "Risk analysis unavailable at this time."

    @staticmethod
    def _build_explanation_prompt(decision_context: Dict[str, Any]) -> str:
        """Build prompt for loan decision explanation."""
        decision = decision_context.get("decision", "unknown")
        risk_score = decision_context.get("risk_score", 0)
        confidence = decision_context.get("confidence", 0)

        credit_data = decision_context.get("credit_score", {})
        dti_data = decision_context.get("debt_to_income", {})
        employment_data = decision_context.get("employment", {})
        fraud_data = decision_context.get("fraud_check", {})

        prompt = f"""
You are a loan decision analyst. Provide a clear, professional explanation for a loan decision.

DECISION: {decision.upper()}
Risk Score: {risk_score:.2f}/100
Confidence: {confidence:.2f}%

CREDIT PROFILE:
- Score: {credit_data.get('score', 'N/A')}
- Category: {credit_data.get('category', 'N/A')}
- Risk: {credit_data.get('risk', 'N/A')}/100

EMPLOYMENT & INCOME:
- Type: {employment_data.get('type', 'N/A')}
- Income Stability: {employment_data.get('stability', 'N/A')}/100

DEBT-TO-INCOME RATIO:
- Ratio: {dti_data.get('ratio', 'N/A'):.2f}%
- Proposed EMI: ${dti_data.get('proposed_emi', 0):.2f}
- Category: {dti_data.get('category', 'N/A')}

FRAUD CHECK:
- Risk: {fraud_data.get('risk', 0):.2f}/100
- Status: {"Suspected" if fraud_data.get('suspected') else "Clear"}

Provide a concise professional explanation (2-3 paragraphs) of why this decision was made, highlighting:
1. Key strengths of the application (if approved)
2. Key concerns (if rejected)
3. Risk factors considered
4. Next steps or recommendations
"""
        return prompt

    @staticmethod
    def _build_risk_analysis_prompt(applicant_data: Dict[str, Any]) -> str:
        """Build prompt for risk analysis."""
        prompt = f"""
You are a financial risk analyst. Analyze this loan applicant's risk profile.

APPLICANT DATA:
- Age: {applicant_data.get('age', 'N/A')}
- Employment: {applicant_data.get('employment_type', 'N/A')}
- Monthly Income: ${applicant_data.get('monthly_income', 0):.2f}
- Credit Score: {applicant_data.get('credit_score', 'N/A')}
- Loan Amount: ${applicant_data.get('loan_amount', 0):.2f}
- Existing Liabilities: ${applicant_data.get('existing_liabilities', 0):.2f}

Provide a brief risk analysis (2-3 sentences) identifying:
1. Primary risk factors
2. Mitigating factors
3. Overall risk assessment
"""
        return prompt


# Singleton instance
_claude_client: Optional[ClaudeClient] = None


def get_claude_client() -> ClaudeClient:
    """Get or create Claude client singleton."""
    global _claude_client
    if _claude_client is None:
        _claude_client = ClaudeClient()
    return _claude_client
