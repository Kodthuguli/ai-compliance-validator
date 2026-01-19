from typing import List
import time
import os

from agents.extractor_agent import ExtractorAgent
from agents.validator_agent import ValidatorAgent
from agents.resolver_agent import ResolverAgent

from models.invoice import Invoice
from models.decision import FinalDecision
from models.violation import Violation

from state.db import initialize_db
from state.repositories import InvoiceRepository

from logs.logger import get_logger


class CompliancePipeline:
    """
    Compliance Pipeline
    -------------------
    Orchestrates the end-to-end flow:
    Extract → Validate → Resolve → (Optional) Persist State

    This pipeline demonstrates:
    - Agent orchestration
    - Optional stateful validation using a database
    - Observability and performance tracking
    """

    def __init__(self):
        self.extractor = ExtractorAgent()
        self.validator = ValidatorAgent()
        self.resolver = ResolverAgent()
        self.logger = get_logger("CompliancePipeline")

        
        self.enable_db_state = (
            os.getenv("ENABLE_DB_STATE", "false").lower() == "true"
        )

        if self.enable_db_state:
            initialize_db()
            self.invoice_repo = InvoiceRepository()
            self.logger.info("DB state management ENABLED")
        else:
            self.invoice_repo = None
            self.logger.info("DB state management DISABLED")

    def process_invoices_from_json(self, file_path: str) -> List[FinalDecision]:
        """
        End-to-end processing of invoices from a JSON file.

        Steps:
        1. Extract invoices
        2. (Optional) Perform stateful checks (duplicate detection)
        3. Run deterministic validations
        4. Resolve ambiguities and produce final decisions
        5. (Optional) Persist invoice state
        """

        self.logger.info(f"Starting invoice processing from file: {file_path}")

        decisions: List[FinalDecision] = []

        
        invoices: List[Invoice] = self.extractor.extract_from_json(file_path)
        self.logger.info(f"Extracted {len(invoices)} invoices")

        
        for invoice in invoices:
            start_time = time.time()
            self.logger.info(f"Processing invoice {invoice.invoice_id}")

            
            if self.enable_db_state and self.invoice_repo.is_duplicate(invoice.invoice_id):
                self.logger.info(
                    f"Duplicate invoice detected: {invoice.invoice_id}"
                )

                decision = FinalDecision(
                    invoice_id=invoice.invoice_id,
                    status="REVIEW",
                    confidence_score=0.9,
                    violations=[
                        Violation(
                            code="DUPLICATE_INVOICE",
                            category="A",
                            description=(
                                "Duplicate invoice detected in the system."
                            ),
                            severity="HIGH",
                            rule_id="A2",
                            suggested_action=(
                                "Verify whether this invoice has already "
                                "been processed before payment."
                            )
                        )
                    ],
                    reasoning_summary=(
                        "Invoice has already been processed earlier, "
                        "triggering duplicate detection."
                    ),
                    escalate_to_human=True,
                    recommended_action="Manual verification required."
                )

                decisions.append(decision)
                continue

            
            validation_result = self.validator.validate(invoice)
            final_decision = self.resolver.resolve(invoice, validation_result)

            # Persist invoice as processed (STATE UPDATE)
            if self.enable_db_state:
                self.invoice_repo.mark_processed(invoice.invoice_id)

            duration_ms = int((time.time() - start_time) * 1000)

            self.logger.info(
                f"Invoice {invoice.invoice_id} processed | "
                f"Status={final_decision.status} | "
                f"Confidence={final_decision.confidence_score} | "
                f"Escalate={final_decision.escalate_to_human} | "
                f"Time={duration_ms}ms"
            )

            decisions.append(final_decision)

        self.logger.info("Completed invoice processing run")
        return decisions

    def process_single_invoice(self, invoice: Invoice) -> FinalDecision:
        """
        Process a single invoice object (useful for testing or API usage).
        """

        self.logger.info(f"Processing single invoice {invoice.invoice_id}")
        start_time = time.time()

        # Stateful duplicate check
        if self.enable_db_state and self.invoice_repo.is_duplicate(invoice.invoice_id):
            return FinalDecision(
                invoice_id=invoice.invoice_id,
                status="REVIEW",
                confidence_score=0.9,
                violations=[
                    Violation(
                        code="DUPLICATE_INVOICE",
                        category="A",
                        description="Duplicate invoice detected in the system.",
                        severity="HIGH",
                        rule_id="A2",
                        suggested_action="Verify duplicate invoice."
                    )
                ],
                reasoning_summary="Duplicate invoice detected via state check.",
                escalate_to_human=True,
                recommended_action="Manual verification required."
            )

        validation_result = self.validator.validate(invoice)
        final_decision = self.resolver.resolve(invoice, validation_result)

        if self.enable_db_state:
            self.invoice_repo.mark_processed(invoice.invoice_id)

        duration_ms = int((time.time() - start_time) * 1000)

        self.logger.info(
            f"Single invoice {invoice.invoice_id} processed | "
            f"Status={final_decision.status} | "
            f"Confidence={final_decision.confidence_score} | "
            f"Time={duration_ms}ms"
        )

        return final_decision
