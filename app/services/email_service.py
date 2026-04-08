"""
Mock email service — logs invoice details to a file and console.
Replace the _send() method body with real SMTP / SendGrid logic in production.
"""
import logging
import datetime
from pathlib import Path

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmailService:
    """Handles invoice dispatch.  Currently: mock / log only."""

    def send_invoice(
        self,
        *,
        customer_email: str,
        purchase_id: int,
        items: list[dict],
        summary: dict,
    ) -> None:
        """Called from a background task — must not raise to avoid crashing worker."""
        try:
            self._send(
                customer_email=customer_email,
                purchase_id=purchase_id,
                items=items,
                summary=summary,
            )
        except Exception as exc:  # pragma: no cover
            logger.error("Invoice email failed for purchase %s: %s", purchase_id, exc)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _send(
        self,
        *,
        customer_email: str,
        purchase_id: int,
        items: list[dict],
        summary: dict,
    ) -> None:
        timestamp = datetime.datetime.utcnow().isoformat()
        lines = [
            "=" * 60,
            f"INVOICE — Purchase #{purchase_id}",
            f"To     : {customer_email}",
            f"Date   : {timestamp}",
            "-" * 60,
        ]
        for item in items:
            lines.append(
                f"  {item['product_name']:<30} x{item['quantity']:>3}"
                f"  @ {item['unit_price']:>8.2f}"
                f"  = {item['total_price_for_item']:>10.2f}"
            )
        lines += [
            "-" * 60,
            f"  Sub-total (excl. tax) : {summary['total_price_without_tax']:>10.2f}",
            f"  Total tax             : {summary['total_tax']:>10.2f}",
            f"  Net price (inc. tax)  : {summary['net_price']:>10.2f}",
            f"  Rounded net price     : {summary['rounded_net_price']:>10.2f}",
            f"  Cash paid             : {summary['cash_paid']:>10.2f}",
            f"  Balance due           : {summary['balance']:>10.2f}",
            "=" * 60,
        ]
        message = "\n".join(lines)

        # Log to console
        logger.info("\n%s", message)

        # Append to log file
        log_path = Path(settings.email_log_file)
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(message + "\n\n")