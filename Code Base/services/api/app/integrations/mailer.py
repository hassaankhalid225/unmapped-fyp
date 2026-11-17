"""Optional SMTP email helper for password reset & booking confirmations."""

from __future__ import annotations

import asyncio
import smtplib
from email.message import EmailMessage

import structlog

from app.core.config import settings

log = structlog.get_logger()


def _send_sync(to_email: str, subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.smtp_from_email
    msg["To"] = to_email
    msg.set_content(body)
    with smtplib.SMTP(settings.smtp_host or "", settings.smtp_port, timeout=10) as smtp:
        smtp.starttls()
        if settings.smtp_user and settings.smtp_password:
            smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(msg)


async def send_email(to_email: str, subject: str, body: str) -> bool:
    """Send an email if SMTP is configured; otherwise log cleanly without failing."""
    if not settings.smtp_host:
        log.info("mailer.skipped_no_smtp", to=to_email, subject=subject)
        return False
    try:
        await asyncio.to_thread(_send_sync, to_email, subject, body)
        log.info("mailer.sent", to=to_email, subject=subject)
        return True
    except Exception:
        log.exception("mailer.failed", to=to_email, subject=subject)
        return False
