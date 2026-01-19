from state.db import get_connection
from logs.logger import get_logger


class InvoiceRepository:
    """
    Repository for invoice state tracking.
    """

    def __init__(self):
        self.logger = get_logger("InvoiceRepository")

    def is_duplicate(self, invoice_id: str) -> bool:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT 1 FROM processed_invoices WHERE invoice_id = ?",
            (invoice_id,)
        )
        row = cursor.fetchone()
        conn.close()

        is_dup = row is not None

        self.logger.info(
            f"Duplicate check | Invoice={invoice_id} | IsDuplicate={is_dup}"
        )

        return is_dup

    def mark_processed(self, invoice_id: str):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT OR IGNORE INTO processed_invoices (invoice_id) VALUES (?)",
            (invoice_id,)
        )

        conn.commit()
        conn.close()

        self.logger.info(
            f"Invoice marked as processed | Invoice={invoice_id}"
        )
