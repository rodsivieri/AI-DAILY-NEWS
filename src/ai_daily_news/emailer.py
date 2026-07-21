from __future__ import annotations

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from .config import Settings

logger = logging.getLogger(__name__)


def send_digest_email(subject: str, html_body: str, settings: Settings) -> bool:
    if not (
        settings.smtp_host
        and settings.smtp_user
        and settings.smtp_password
        and settings.digest_recipients
    ):
        logger.info("SMTP not fully configured; skipping email send.")
        return False

    message = MIMEMultipart("alternative")
    message["Subject"] = subject
    message["From"] = settings.smtp_user
    message["To"] = ", ".join(settings.digest_recipients)
    message.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(settings.smtp_user, settings.digest_recipients, message.as_string())

    return True
