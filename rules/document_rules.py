from typing import List
import re

from models.invoice import Invoice
from models.violation import Violation


def validate_document_authenticity(invoice: Invoice) -> List[Violation]:
    """
    Category A: Document Authenticity checks (deterministic only).

    Implemented checks (representative subset):
    - A1: Invoice number presence & basic format sanity
    - A5: Invoice date presence
    - A6: Seller name & GSTIN presence
    - A7: Buyer GSTIN presence

    High-complexity checks (tampering, sequencing, signatures)
    are intentionally excluded and handled later via reasoning/escalation.
    """

    violations: List[Violation] = []

    # A1: Invoice number validation
    if not invoice.invoice_number:
        violations.append(
            Violation(
                code="MISSING_INVOICE_NUMBER",
                category="A",
                rule_id="A1",
                description="Invoice number is missing.",
                severity="HIGH",
                suggested_action="Request corrected invoice with valid invoice number."
            )
        )
    else:
        # Basic sanity check: allow alphanumeric with - and /
        pattern = r"^[A-Za-z0-9\-\/]+$"
        if not re.match(pattern, invoice.invoice_number):
            violations.append(
                Violation(
                    code="INVALID_INVOICE_NUMBER_FORMAT",
                    category="A",
                    rule_id="A1",
                    description="Invoice number format appears invalid.",
                    severity="MEDIUM",
                    suggested_action="Verify invoice numbering format with vendor."
                )
            )

    # A5: Invoice date presence
    if not invoice.invoice_date:
        violations.append(
            Violation(
                code="MISSING_INVOICE_DATE",
                category="A",
                rule_id="A5",
                description="Invoice date could not be determined.",
                severity="HIGH",
                suggested_action="Clarify or correct the invoice issue date."
            )
        )

    # A6: Seller details presence
    if not invoice.seller_name:
        violations.append(
            Violation(
                code="MISSING_SELLER_NAME",
                category="A",
                rule_id="A6",
                description="Seller name is missing on the invoice.",
                severity="HIGH",
                suggested_action="Request seller details from the vendor."
            )
        )

    if not invoice.seller_gstin:
        violations.append(
            Violation(
                code="MISSING_SELLER_GSTIN",
                category="A",
                rule_id="A6",
                description="Seller GSTIN is missing on the invoice.",
                severity="HIGH",
                suggested_action="Obtain a valid GSTIN from the seller."
            )
        )

    # A7: Buyer GSTIN presence
    if not invoice.buyer_gstin:
        violations.append(
            Violation(
                code="MISSING_BUYER_GSTIN",
                category="A",
                rule_id="A7",
                description="Buyer GSTIN is missing on the invoice.",
                severity="MEDIUM",
                suggested_action="Verify whether buyer GSTIN is applicable for this invoice."
            )
        )

    return violations
