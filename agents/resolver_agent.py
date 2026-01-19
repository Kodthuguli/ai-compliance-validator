import os
from typing import List

from dotenv import load_dotenv

from models.invoice import Invoice
from models.validation_result import ValidationResult
from models.decision import FinalDecision
from models.violation import Violation

from logs.logger import get_logger
from tools.gst_portal_mock import GSTPortalClient
from tools.llm_client import GroqLLMClient
from agents.judge_agent import JudgeAgent

load_dotenv()


class ResolverAgent:
    """
    Resolver Agent
    --------------
    Handles ambiguity, conflicting regulations, and risk-based decisions
    using real LLM reasoning with secondary LLM evaluation (LLM-as-Judge).
    """

    CONFIDENCE_THRESHOLD = 0.70

    def __init__(self):
        self.logger = get_logger("ResolverAgent")

        # External tools
        self.gst_client = GSTPortalClient()

        # LLMs
        self.primary_llm = GroqLLMClient(
            model_name="llama-3.1-8b-instant"
        )
        self.judge_agent = JudgeAgent()

        # Cost tracking
        self.total_llm_cost = 0.0

    def resolve(
        self,
        invoice: Invoice,
        validation_result: ValidationResult
    ) -> FinalDecision:
        """
        Produces a final compliance decision with confidence scoring,
        LLM reasoning, and optional human escalation.
        """

        self.logger.info(
            f"Resolving compliance decision for invoice {invoice.invoice_id}"
        )

        violations = validation_result.violations

        # ------------------------------------------------
        # TOOL INTEGRATION: GST PORTAL MOCK API
        # ------------------------------------------------
        gst_validation_result = None
        if invoice.seller_gstin:
            gst_validation_result = self.gst_client.validate_gstin(
                invoice.seller_gstin
            )

            self.logger.info(
                f"GST portal validation | "
                f"Invoice={invoice.invoice_id} | "
                f"GSTIN={invoice.seller_gstin} | "
                f"Result={gst_validation_result}"
            )

        # ------------------------------------------------
        # 1. No violations → PASS
        # ------------------------------------------------
        if not violations:
            self.logger.info(
                f"Invoice {invoice.invoice_id} has no violations | PASS"
            )
            return FinalDecision(
                invoice_id=invoice.invoice_id,
                status="PASS",
                confidence_score=0.95,
                violations=[],
                reasoning_summary="All deterministic compliance checks passed.",
                escalate_to_human=False,
                recommended_action="Proceed with payment."
            )

        # ------------------------------------------------
        # 2. Identify risk level
        # ------------------------------------------------
        high_risk_violations = [
            v for v in violations if v.severity == "HIGH"
        ]

        needs_reasoning = (
            len(high_risk_violations) > 0
            or len(violations) > 2
            or invoice.total_amount > 1_000_000
        )

        self.logger.info(
            f"Invoice {invoice.invoice_id} | "
            f"Violations={len(violations)} | "
            f"HighRisk={len(high_risk_violations)} | "
            f"NeedsReasoning={needs_reasoning}"
        )

        # ------------------------------------------------
        # 3. Deterministic FAIL (no ambiguity)
        # ------------------------------------------------
        if not needs_reasoning:
            self.logger.info(
                f"Invoice {invoice.invoice_id} resolved deterministically | FAIL"
            )
            return FinalDecision(
                invoice_id=invoice.invoice_id,
                status="FAIL",
                confidence_score=0.85,
                violations=violations,
                reasoning_summary=(
                    "Deterministic compliance violations detected "
                    "with no significant ambiguity."
                ),
                escalate_to_human=False,
                recommended_action="Reject invoice or request correction."
            )

        # ------------------------------------------------
        # 4. LLM REASONING (Primary LLM)
        # ------------------------------------------------
        self.logger.info(
            f"Invoking primary LLM reasoning for invoice {invoice.invoice_id}"
        )

        reasoning, confidence = self._reason_with_llm(
            invoice,
            violations
        )

        # Slight penalty if GST portal flags GSTIN issues
        if gst_validation_result and not gst_validation_result.get("valid", True):
            confidence = max(0.5, confidence - 0.1)
            reasoning += (
                " Additionally, GST portal validation indicates "
                "potential issues with the seller GSTIN."
            )

        # ------------------------------------------------
        # 5. Escalation decision
        # ------------------------------------------------
        escalate = confidence < self.CONFIDENCE_THRESHOLD
        status = "REVIEW" if escalate else "FAIL"

        self.logger.info(
            f"Invoice {invoice.invoice_id} | "
            f"Decision={status} | "
            f"Confidence={confidence} | "
            f"Escalate={escalate}"
        )

        self.logger.info(
            f"Total LLM cost accumulated: ${self.total_llm_cost:.6f}"
        )

        return FinalDecision(
            invoice_id=invoice.invoice_id,
            status=status,
            confidence_score=confidence,
            violations=violations,
            reasoning_summary=reasoning,
            escalate_to_human=escalate,
            recommended_action=(
                "Manual review required."
                if escalate
                else "Reject invoice or request clarification."
            )
        )

    def _reason_with_llm(
        self,
        invoice: Invoice,
        violations: List[Violation]
    ):
        """
        Performs real LLM-based reasoning and evaluates it
        using a secondary LLM (Judge).
        """

        system_prompt = (
            "You are an expert Indian GST and TDS compliance officer. "
            "Give genuine reason and avoid assumptions and if you dont know say so."
        )

        user_prompt = f"""
Invoice ID: {invoice.invoice_id}
Invoice Amount: {invoice.total_amount}

Violations:
{violations}

Tasks:
1. Explain where compliance is ambiguous or conflicting.
2. Recommend the correct action.
3. Suggest an appropriate confidence level.
"""

        # Primary LLM call
        llm_response = self.primary_llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        )

        self.total_llm_cost += llm_response["cost"]

        reasoning = llm_response["content"]

        # Base confidence heuristic
        confidence = max(0.5, 1.0 - (0.1 * len(violations)))

        # ------------------------------------------------
        # LLM-AS-JUDGE EVALUATION
        # ------------------------------------------------
        judge_result = self.judge_agent.evaluate(
            violations=violations,
            llm_reasoning=reasoning,
            llm_confidence=confidence
        )

        self.total_llm_cost += judge_result["cost"]

        self.logger.info(
            f"LLM Judge evaluation | RawResponse={judge_result['content']}"
        )

        return reasoning, confidence
