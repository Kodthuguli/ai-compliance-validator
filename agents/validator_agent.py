from models.invoice import Invoice
from models.validation_result import ValidationResult
from models.violation import Violation

from rules.document_rules import validate_document_authenticity
from rules.gst_rules import validate_gst_compliance
from rules.arithmetic_rules import validate_arithmetic
from rules.tds_rules import validate_tds
from rules.policy_rules import validate_company_policy

from logs.logger import get_logger
from tools.tds_calculator import TDSCalculator


class ValidatorAgent:
    """
    Validator Agent
    ----------------
    Executes deterministic compliance checks across
    Categories A–E using rule modules and external tools.
    """

    def __init__(self):
        self.logger = get_logger("ValidatorAgent")
        self.tds_calculator = TDSCalculator()

    def validate(self, invoice: Invoice) -> ValidationResult:
        """
        Runs all deterministic validations on a single invoice.
        """
        self.logger.info(
            f"Starting validation for invoice {invoice.invoice_id}"
        )

        result = ValidationResult(invoice_id=invoice.invoice_id)

        # -------------------------
        # Category A: Document
        # -------------------------
        doc_violations = validate_document_authenticity(invoice)
        self._merge(result, doc_violations, category="A")

        # -------------------------
        # Category B: GST
        # -------------------------
        gst_violations = validate_gst_compliance(invoice)
        self._merge(result, gst_violations, category="B")

        # -------------------------
        # Category C: Arithmetic
        # -------------------------
        arithmetic_violations = validate_arithmetic(invoice)
        self._merge(result, arithmetic_violations, category="C")

        # -------------------------
        # Category D: TDS (rules)
        # -------------------------
        tds_violations = validate_tds(invoice)
        self._merge(result, tds_violations, category="D")

        # -------------------------
        # TOOL INTEGRATION: TDS Calculator
        # -------------------------
        if invoice.subtotal > 0:
            # DEMO assumption: Rent u/s 194I → 10% TDS on gross (including GST)
            expected_tds = self.tds_calculator.calculate_tds(
                base_amount=invoice.subtotal,
                rate_percent=10,
                include_gst=True,
                gst_amount=invoice.gst_amount
            )

            actual_tds = invoice.tds_amount or 0.0

            if abs(expected_tds - actual_tds) > 1:
                self.logger.info(
                    f"TDS mismatch for invoice {invoice.invoice_id} | "
                    f"Expected={expected_tds}, Actual={actual_tds}"
                )

                result.violations.append(
                    Violation(
                        code="TDS_AMOUNT_MISMATCH",
                        category="D",
                        description=(
                            f"TDS mismatch. Expected {expected_tds}, "
                            f"found {actual_tds}."
                        ),
                        severity="HIGH",
                        rule_id="D10",
                        suggested_action=(
                            "Recalculate TDS as per applicable section "
                            "and ensure GST treatment is correct."
                        )
                    )
                )
                result.failed_checks.append("D10")

        # -------------------------
        # Category E: Policy
        # -------------------------
        policy_violations = validate_company_policy(invoice)
        self._merge(result, policy_violations, category="E")

        self.logger.info(
            f"Validation completed for invoice {invoice.invoice_id} | "
            f"Violations={len(result.violations)} | "
            f"FailedChecks={len(result.failed_checks)}"
        )

        return result

    def _merge(self, result: ValidationResult, violations: list, category: str):
        """
        Merges rule violations into the ValidationResult.
        """
        if violations:
            for violation in violations:
                result.violations.append(violation)
                if violation.rule_id:
                    result.failed_checks.append(violation.rule_id)
        else:
            # If no violations, mark category as passed
            result.passed_checks.append(category)
