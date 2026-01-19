from typing import List

from models.invoice import Invoice
from models.violation import Violation


def validate_company_policy(invoice: Invoice) -> List[Violation]:
    """
    Category E: Policy & Business Rules (deterministic, limited scope).

    Implemented checks:
    - E1: Invoice amount vs PO tolerance (±5%) [if PO present]
    - E3: Approved vendor check (basic flag)
    - E6: Approval requirement based on invoice value
    - E7: Duplicate payment hint (single-invoice level)
    - E8: Aging beyond payment terms (basic)
    """

    violations: List[Violation] = []

    # E1: Invoice amount vs PO tolerance (±5%)
    po_amount = getattr(invoice, "po_amount", None)
    if po_amount is not None:
        lower_bound = po_amount * 0.95
        upper_bound = po_amount * 1.05

        if not (lower_bound <= invoice.total_amount <= upper_bound):
            violations.append(
                Violation(
                    code="PO_AMOUNT_TOLERANCE_EXCEEDED",
                    category="E",
                    rule_id="E1",
                    description=(
                        f"Invoice amount {invoice.total_amount} exceeds "
                        f"allowed PO tolerance (±5%) for PO amount {po_amount}."
                    ),
                    severity="MEDIUM",
                    suggested_action="Obtain PO amendment or approval."
                )
            )

    # E3: Approved vendor check (basic placeholder)
    is_approved_vendor = getattr(invoice, "is_approved_vendor", None)
    if is_approved_vendor is False:
        violations.append(
            Violation(
                code="UNAPPROVED_VENDOR",
                category="E",
                rule_id="E3",
                description="Invoice raised by a vendor not on the approved vendor list.",
                severity="HIGH",
                suggested_action="Route for vendor approval or reject invoice."
            )
        )

    # E6: Approval hierarchy based on invoice value
    if invoice.total_amount > 500_000:
        approver = getattr(invoice, "approved_by", None)
        if not approver:
            violations.append(
                Violation(
                    code="MISSING_HIGH_VALUE_APPROVAL",
                    category="E",
                    rule_id="E6",
                    description=(
                        "High-value invoice (> ₹5,00,000) lacks mandatory approval."
                    ),
                    severity="HIGH",
                    suggested_action="Obtain appropriate management approval."
                )
            )

    # E7: Duplicate payment prevention (single-invoice hint)
    payment_reference = getattr(invoice, "payment_reference", None)
    if payment_reference:
        violations.append(
            Violation(
                code="POTENTIAL_DUPLICATE_PAYMENT",
                category="E",
                rule_id="E7",
                description=(
                    "Payment reference already exists on the invoice. "
                    "Potential duplicate payment risk."
                ),
                severity="MEDIUM",
                suggested_action="Verify whether payment has already been processed."
            )
        )

    # E8: Aging beyond payment terms (basic check)
    # E8: Aging beyond payment terms (basic check)
    days_overdue = getattr(invoice, "days_overdue", None)
    if days_overdue is not None and days_overdue > 0:
        violations.append(
            Violation(
                code="PAYMENT_OVERDUE",
                category="E",
                rule_id="E8",
                description=(
                    f"Invoice payment is overdue by {days_overdue} days."
                ),
                severity="LOW",
                suggested_action="Review payment status and expedite if required."
            )
        )


    return violations