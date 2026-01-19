from typing import List

from models.invoice import Invoice
from models.violation import Violation


def validate_tds(invoice: Invoice) -> List[Violation]:
    """
    Category D: TDS Compliance checks (deterministic, limited scope).

    Implemented checks:
    - D1: TDS applicability presence check
    - D3: TDS amount sanity check
    - D5: Single-invoice threshold hint
    - D7: TDS on GST component sanity
    - D9: TAN presence (basic placeholder)
    """

    violations: List[Violation] = []

    # D1: TDS applicability (basic presence check)
    if invoice.total_amount > 30_000 and invoice.tds_amount is None:
        violations.append(
            Violation(
                code="TDS_MISSING",
                category="D",
                rule_id="D1",
                description=(
                    "Invoice value exceeds basic TDS threshold, "
                    "but TDS amount is not provided."
                ),
                severity="MEDIUM",
                suggested_action="Verify TDS applicability for this invoice."
            )
        )

    # D3: TDS amount sanity check
    if invoice.tds_amount is not None:
        if invoice.tds_amount < 0:
            violations.append(
                Violation(
                    code="INVALID_TDS_AMOUNT",
                    category="D",
                    rule_id="D3",
                    description="TDS amount cannot be negative.",
                    severity="HIGH",
                    suggested_action="Correct the TDS amount."
                )
            )

        # Rough upper bound sanity (avoid hardcoding section rates)
        max_reasonable_tds = invoice.subtotal * 0.20
        if invoice.tds_amount > max_reasonable_tds:
            violations.append(
                Violation(
                    code="EXCESSIVE_TDS_AMOUNT",
                    category="D",
                    rule_id="D3",
                    description=(
                        "TDS amount appears excessively high "
                        "relative to the invoice value."
                    ),
                    severity="MEDIUM",
                    suggested_action="Verify TDS rate and section."
                )
            )

    # D5: Single-invoice threshold hint
    if invoice.total_amount < 30_000 and invoice.tds_amount:
        violations.append(
            Violation(
                code="TDS_BELOW_THRESHOLD",
                category="D",
                rule_id="D5",
                description=(
                    "TDS deducted on an invoice below the usual "
                    "single-invoice threshold."
                ),
                severity="LOW",
                suggested_action="Confirm whether TDS deduction is required."
            )
        )

    # D7: TDS on GST component sanity
    if invoice.tds_amount and invoice.gst_amount:
        taxable_base = invoice.subtotal

        # Heuristic: TDS should not be computed on (subtotal + GST)
        if invoice.tds_amount > taxable_base * 0.20:
            violations.append(
                Violation(
                    code="TDS_ON_GST_COMPONENT",
                    category="D",
                    rule_id="D7",
                    description=(
                        "TDS amount appears to include GST component, "
                        "which is generally not applicable."
                    ),
                    severity="MEDIUM",
                    suggested_action="Recalculate TDS excluding GST amount."
                )
            )

    # D9: TAN presence (placeholder for future enhancement)
    tan = getattr(invoice, "tan", None)
    if invoice.tds_amount and not tan:
        violations.append(
            Violation(
                code="MISSING_TAN",
                category="D",
                rule_id="D9",
                description="TAN is missing for an invoice with TDS deduction.",
                severity="LOW",
                suggested_action="Verify TAN details."
            )
        )

    return violations