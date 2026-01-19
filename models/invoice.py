from typing import List, Optional
from datetime import date


class LineItem:
    def __init__(
        self,
        description: str,
        hsn_sac: str,
        quantity: float,
        unit_price: float,
        amount: float,
        gst_rate: float = 0.0
    ):
        self.description = description
        self.hsn_sac = hsn_sac
        self.quantity = quantity
        self.unit_price = unit_price
        self.amount = amount
        self.gst_rate = gst_rate


class Invoice:
    def __init__(
        self,
        invoice_id: str,
        invoice_number: str,
        invoice_date: Optional[date],

        seller_name: Optional[str] = None,
        seller_gstin: Optional[str] = None,
        seller_pan: Optional[str] = None,   # ✅ ADD THIS

        buyer_name: Optional[str] = None,
        buyer_gstin: Optional[str] = None,

        place_of_supply: Optional[str] = None,
        is_inter_state: Optional[bool] = None,

        line_items: Optional[List[LineItem]] = None,

        subtotal: float = 0.0,
        gst_amount: float = 0.0,
        total_amount: float = 0.0,

        tds_amount: float = 0.0,

        source_format: str = "json",
        raw_text: Optional[str] = None
    ):
        self.invoice_id = invoice_id
        self.invoice_number = invoice_number
        self.invoice_date = invoice_date

        self.seller_name = seller_name
        self.seller_gstin = seller_gstin
        self.seller_pan = seller_pan   # ✅ STORE IT

        self.buyer_name = buyer_name
        self.buyer_gstin = buyer_gstin

        self.place_of_supply = place_of_supply
        self.is_inter_state = is_inter_state

        self.line_items = line_items or []

        self.subtotal = subtotal
        self.gst_amount = gst_amount
        self.total_amount = total_amount

        self.tds_amount = tds_amount

        self.source_format = source_format
        self.raw_text = raw_text
