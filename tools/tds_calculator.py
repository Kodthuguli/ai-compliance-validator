from logs.logger import get_logger


class TDSCalculator:
    """
    TDS Calculator Tool
    -------------------
    Encapsulates TDS computation logic so that
    agents do not calculate tax directly.
    """

    def __init__(self):
        self.logger = get_logger("TDSCalculator")

    def calculate_tds(
        self,
        base_amount: float,
        rate_percent: float,
        include_gst: bool = False,
        gst_amount: float = 0.0
    ) -> float:
        """
        Calculates TDS amount.

        Args:
            base_amount: Amount on which TDS is applicable
            rate_percent: TDS rate (e.g. 10 for 10%)
            include_gst: Whether GST should be included in base
            gst_amount: GST amount if applicable
        """

        self.logger.info(
            f"Calculating TDS | Base={base_amount} | "
            f"Rate={rate_percent}% | IncludeGST={include_gst}"
        )

        taxable_amount = base_amount

        if include_gst:
            taxable_amount += gst_amount

        tds = round(taxable_amount * rate_percent / 100, 2)

        self.logger.info(
            f"TDS Computed | Taxable={taxable_amount} | TDS={tds}"
        )

        return tds
