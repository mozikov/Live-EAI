import time

import emails  # type: ignore

from app.infrastructure.config import settings
from app.infrastructure.logging_config import logger


class Mailer:
    def send_email(
        self,
        email_to: str,
        subject: str = "",
        html_content: str = "",
        attempts: int = 3,
        timeout: int = 5,
    ) -> None:
        """Sending an email to a user.

        Args:
            email_to (str): recipient's email.
            subject (str, optional): subject of email.
            html_content (str, optional): content of email.
            attempts (int, optional): attempts to send email. Default 3.
            timeout (int, optional): send timeout.

        """
        logger.info(f"IS EMAIL_SENDING_ENABLED: {settings.EMAIL_SENDING_ENABLED}")
        smtp_options = self._get_smtp_options()
        logger.info(f"SMTP host: {smtp_options.get('host')}")
        logger.info(f"SMTP port: {smtp_options.get('port')}")
        logger.info(f"SMTP tls: {smtp_options.get('tls')}")
        logger.info(f"SMTP user: {smtp_options.get('user')}")

        if settings.EMAIL_SENDING_ENABLED:
            for attempt in range(attempts):
                try:
                    message = emails.html(
                        html=html_content,
                        subject=subject,
                        mail_from=(
                            settings.EMAILS_FROM_NAME,
                            settings.EMAILS_FROM_EMAIL,
                        ),
                    )
                    response = message.send(
                        to=email_to.lower(),
                        smtp=self._get_smtp_options(),
                    )
                    logger.info(
                        f"Attempt {attempt + 1} - send email to {email_to} result: {response}"
                    )

                    if response.status_code == 250:
                        return
                    else:
                        logger.error(
                            f"Failed to send email to {email_to} on attempt {attempt + 1}. "
                            f" Status code: {response.status_code}"
                        )

                except Exception as e:
                    logger.error(
                        f"Attempt {attempt + 1} - error while sending email to {email_to}: {e}"
                    )

                if attempt < attempts - 1:
                    time.sleep(timeout)

            logger.error(
                f"Failed to send email after {attempts} attempts to {email_to}"
            )
            raise Exception(
                f"Failed to send email to {email_to} after {attempts} attempts."
            )

    def _get_smtp_options(self) -> dict[str, str | int | bool | None]:
        smtp_options: dict[str, str | int | bool | None] = {
            "host": settings.SMTP_HOST,
            "port": settings.SMTP_PORT,
        }

        if settings.SMTP_TLS is not None:
            smtp_options["tls"] = settings.SMTP_TLS
        elif settings.SMTP_SSL is not None:
            smtp_options["ssl"] = settings.SMTP_SSL
        if settings.SMTP_USER:
            smtp_options["user"] = settings.SMTP_USER
        if settings.SMTP_PASSWORD:
            smtp_options["password"] = settings.SMTP_PASSWORD

        return smtp_options
