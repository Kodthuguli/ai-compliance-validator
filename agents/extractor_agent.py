import json
from datetime import datetime
from typing import List

from models.invoice import Invoice, LineItem
from logs.logger import get_logger


class ExtractorAgent:
    """
    Extractor Agent
    ----------------
    Responsible for parsing raw invoice data (JSON for now)
    and converting it into a normalized Invoice model.
    """

    def __init__(self):
        self.logger = get_logger("ExtractorAgent")

    def extract_from_json(self, file_path: str) -> List[Invoice]:
        """
        Extracts invoices from a JSON file.

        Supports BOTH formats:
        1. { "invoices": [ ... ] }
        2. [ { ... }, { ... } ]
        """
        with open(file_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        # Handle multiple possible JSON structures
        if isinstance(raw_data, dict):
            raw_invoices = raw_data.get("invoices", [])
        elif isinstance(raw_data, list):
            raw_invoices = raw_data
        else:
            raw_invoices = []

        invoices = []

        for raw_invoice in raw_invoices:
            invoice = self._parse_single_invoice(raw_invoice)
            invoices.append(invoice)

            # Observability: confirm GSTIN extraction
            self.logger.info(
                f"Extracted invoice {invoice.invoice_id} | "
                f"Seller GSTIN={invoice.seller_gstin}"
            )

        return invoices

    def _parse_single_invoice(self, raw: dict) -> Invoice:
        """
        Parses a single raw invoice dictionary into an Invoice model.
        """

        invoice_date = self._parse_date(raw.get("invoice_date"))

        # ----------------------------
        # Handle nested vendor & buyer
        # ----------------------------
        vendor = raw.get("vendor", {}) or {}
        buyer = raw.get("buyer", {}) or {}

        # ----------------------------
        # Parse line items
        # ----------------------------
        line_items = []
        for item in raw.get("line_items", []):
            line_items.append(
                LineItem(
                    description=item.get("description", "").strip(),
                    hsn_sac=item.get("hsn_sac"),
                    quantity=self._safe_float(item.get("quantity")),
                    unit_price=self._safe_float(
                        item.get("unit_price") or item.get("rate")
                    ),
                    amount=self._safe_float(item.get("amount")),
                    gst_rate=self._safe_float(item.get("gst_rate"))
                )
            )

        invoice = Invoice(
            invoice_id=raw.get("invoice_id"),
            invoice_number=raw.get("invoice_number"),
            invoice_date=invoice_date,

            # Seller (Vendor)
            seller_name=vendor.get("name", "").strip(),
            seller_gstin=self._normalize_gstin(vendor.get("gstin")),
            seller_pan=vendor.get("pan"),

            # Buyer
            buyer_name=buyer.get("name", "").strip(),
            buyer_gstin=self._normalize_gstin(buyer.get("gstin")),

            # Location / tax context
            place_of_supply=raw.get("place_of_supply"),
            is_inter_state=raw.get("is_inter_state"),

            # Financials
            line_items=line_items,
            subtotal=self._safe_float(raw.get("subtotal")),
            gst_amount=self._safe_float(
                raw.get("gst_amount") or raw.get("total_tax")
            ),
            total_amount=self._safe_float(raw.get("total_amount")),

            # TDS
            tds_amount=self._safe_float(raw.get("tds_amount")),

            # Metadata
            source_format="json",
            raw_text=None
        )

        return invoice

    def _parse_date(self, date_str: str):
        """
        Attempts to parse invoice date from multiple formats.
        """
        if not date_str:
            return None

        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue

        return None

    def _normalize_gstin(self, gstin: str):
        """
        Normalizes GSTIN by uppercasing and fixing common OCR mistakes.
        """
        if not gstin:
            return None

        gstin = gstin.strip().upper()
        gstin = gstin.replace("O", "0").replace("I", "1")

        return gstin

    def _safe_float(self, value):
        """
        Safely converts a value to float.
        """
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0
