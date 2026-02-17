from datetime import timedelta

from app.infrastructure.config import settings
from app.infrastructure.security import create_access_token
from app.repositories.user_repository import UserRepository
from app.services.mailer import Mailer
from app.services.translation_manager import TranslationManager


class ResendActivationUseCase:
    def __init__(self, user_repo: UserRepository, mailer: Mailer):
        self.user_repo = user_repo
        self.mailer = mailer
        self.tm = TranslationManager()

    def execute(self, email: str) -> None:
        user = self.user_repo.get_user_by_email(email=email)

        if not user:
            raise ValueError(self.tm._("User not found"))
        if user.is_active:
            raise ValueError(self.tm._("Account already activated"))

        access_token_expires = timedelta(hours=24)
        token = create_access_token(user.id, expires_delta=access_token_expires)
        activation_link = f"{settings.FRONTEND_HOST}/activate/{token}"

        html = f"""
        <html>
            <body>
                <h2>{self.tm._('Hello')}, {user.full_name}!</h2>
                <p>{self.tm._('Thank you for signing up! Please activate your account by clicking the link below:')}</p>
                <a href="{activation_link}">{self.tm._('Activate your account')}</a>
                <p>{self.tm._('If you did not sign up for this account, you can ignore this email.')}</p>
            </body>
        </html>
        """
        self.mailer.send_email(
            email_to=user.email,
            subject=self.tm._("Verify your email please"),
            html_content=html,
        )
