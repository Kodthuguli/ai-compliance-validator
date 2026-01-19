from typing import List

from models.invoice import Invoice
from models.violation import Violation


def validate_arithmetic(invoice: Invoice) -> List[Violation]:
    """
    Category C: Arithmetic & Calculation checks (deterministic).

    Implemented checks:
    - C1: Line item quantity × unit price = amount (₹1 tolerance)
    - C2: Subtotal matches sum of line items
    - C3: GST calculation accuracy (₹1 tolerance)
    - C5: Total amount rounding sanity check
    """

    violations: List[Violation] = []

    # C1: Line item calculation check
    for idx, item in enumerate(invoice.line_items, start=1):
        expected_amount = round(item.quantity * item.unit_price, 2)

        if abs(expected_amount - item.amount) > 1.0:
            violations.append(
                Violation(
                    code="LINE_ITEM_CALCULATION_MISMATCH",
                    category="C",
                    rule_id="C1",
                    description=(
                        f"Line item {idx} amount mismatch. "
                        f"Expected {expected_amount}, found {item.amount}."
                    ),
                    severity="MEDIUM",
                    suggested_action="Verify quantity and unit price calculations."
                )
            )

    # C2: Subtotal vs sum of line items
    calculated_subtotal = round(
        sum(item.amount for item in invoice.line_items), 2
    )

    if abs(calculated_subtotal - invoice.subtotal) > 1.0:
        violations.append(
            Violation(
                code="SUBTOTAL_MISMATCH",
                category="C",
                rule_id="C2",
                description=(
                    f"Subtotal mismatch. Expected {calculated_subtotal}, "
                    f"found {invoice.subtotal}."
                ),
                severity="HIGH",
                suggested_action="Verify subtotal calculation."
            )
        )

    # C3: GST calculation accuracy
    expected_gst = 0.0
    for item in invoice.line_items:
        if item.gst_rate is not None:
            expected_gst += (item.amount * item.gst_rate / 100)

    expected_gst = round(expected_gst, 2)

    if abs(expected_gst - invoice.gst_amount) > 1.0:
        violations.append(
            Violation(
                code="GST_CALCULATION_MISMATCH",
                category="C",
                rule_id="C3",
                description=(
                    f"GST amount mismatch. Expected {expected_gst}, "
                    f"found {invoice.gst_amount}."
                ),
                severity="HIGH",
                suggested_action="Verify GST rate and tax calculation."
            )
        )

    # C5: Total amount rounding sanity check
    calculated_total = round(
        invoice.subtotal + invoice.gst_amount, 2
    )

    if abs(calculated_total - invoice.total_amount) > 1.0:
        violations.append(
            Violation(
                code="TOTAL_AMOUNT_MISMATCH",
                category="C",
                rule_id="C5",
                description=(
                    f"Total amount mismatch. Expected {calculated_total}, "
                    f"found {invoice.total_amount}."
                ),
                severity="MEDIUM",
                suggested_action="Verify rounding and total computation."
            )
        )

    return violations
