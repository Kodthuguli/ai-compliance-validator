from typing import List
import re

from models.invoice import Invoice
from models.violation import Violation


def validate_gst_compliance(invoice: Invoice) -> List[Violation]:
    """
    Category B: GST Compliance checks (deterministic, limited scope).

    Implemented checks:
    - B1: GSTIN format validation
    - B3: GSTIN state code vs place of supply sanity
    - B6: GST rate sanity check (0–28%)
    - B7/B8: Inter-state vs intra-state GST structure consistency
    """

    violations: List[Violation] = []

    # B1: GSTIN format validation
    if invoice.seller_gstin:
        gstin_pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"

        if not re.match(gstin_pattern, invoice.seller_gstin):
            violations.append(
                Violation(
                    code="INVALID_GSTIN_FORMAT",
                    category="B",
                    rule_id="B1",
                    description="Seller GSTIN format is invalid.",
                    severity="HIGH",
                    suggested_action="Verify seller GSTIN."
                )
            )

    # B3: GSTIN state code vs place of supply
    if invoice.seller_gstin and invoice.place_of_supply:
        gstin_state_code = invoice.seller_gstin[:2]

        if gstin_state_code != invoice.place_of_supply:
            violations.append(
                Violation(
                    code="GSTIN_STATE_MISMATCH",
                    category="B",
                    rule_id="B3",
                    description=(
                        f"GSTIN state code ({gstin_state_code}) does not match "
                        f"place of supply ({invoice.place_of_supply})."
                    ),
                    severity="MEDIUM",
                    suggested_action="Verify place of supply details."
                )
            )

    # B6: GST rate sanity check
    for item in invoice.line_items:
        if item.gst_rate is not None:
            if item.gst_rate < 0 or item.gst_rate > 28:
                violations.append(
                    Violation(
                        code="INVALID_GST_RATE",
                        category="B",
                        rule_id="B6",
                        description=f"GST rate {item.gst_rate}% is outside valid range.",
                        severity="HIGH",
                        suggested_action="Verify applicable GST rate."
                    )
                )

    # B7 & B8: Inter-state vs intra-state GST structure sanity
    if invoice.is_inter_state is not None:
        for item in invoice.line_items:
            if item.gst_rate is None:
                continue

            # Intra-state supplies should have even GST rates (CGST + SGST)
            if not invoice.is_inter_state and item.gst_rate % 2 != 0:
                violations.append(
                    Violation(
                        code="INVALID_GST_STRUCTURE",
                        category="B",
                        rule_id="B8",
                        description=(
                            "GST structure does not align with intra-state supply "
                            "(expected CGST + SGST)."
                        ),
                        severity="MEDIUM",
                        suggested_action="Verify tax type (CGST/SGST vs IGST)."
                    )
                )

    return violations