from datetime import timedelta

from app.enums.role_enum import RoleEnum
from app.infrastructure.config import settings
from app.infrastructure.logging_config import logger
from app.infrastructure.security import create_access_token, get_password_hash
from app.models.user.user_create import UserCreate
from app.models.user.user_public import UserPublic
from app.models.user.user_table import User
from app.repositories.user_repository import UserRepository
from app.services.mailer import Mailer
from app.services.translation_manager import TranslationManager


class CreateUserUseCase:
    def __init__(self, user_repo: UserRepository, mailer: Mailer):
        self.user_repo = user_repo
        self.mailer = mailer
        self.tm = TranslationManager()

    def execute(self, user_data: UserCreate) -> UserPublic:
        if self.user_repo.get_user_by_email(email=user_data.email):
            raise ValueError(self.tm._("A user with this email already exists"))

        if not user_data.is_agreed:
            raise ValueError(
                self.tm._(
                    "Consent to use the service in accordance with the application rules has not been given"
                )
            )

        user_role = self.user_repo.get_role_by_name(RoleEnum.USER.value)
        if user_role is None:
            raise RuntimeError(self.tm._("Role does not exist"))

        user = self.user_repo.add(
            User.model_validate(
                user_data,
                update={
                    "hashed_password": get_password_hash(user_data.password),
                    "roles": [user_role],
                },
            )
        )
        access_token_expires = timedelta(hours=24)
        token = create_access_token(user.id, expires_delta=access_token_expires)
        activation_link = f"{settings.FRONTEND_HOST}/activate/{token}"
        html = f"""
        <html>
            <body>
                <h2>{self.tm._('Hello')}, {user_data.full_name}!</h2>
                <p>{self.tm._('Thank you for signing up! Please activate your account by clicking the link below:')}</p>
                <a href="{activation_link}">{self.tm._('Activate your account')}</a>
                <p>{self.tm._('If you did not sign up for this account, you can ignore this email.')}</p>
            </body>
        </html>
        """

        try:
            self.mailer.send_email(
                email_to=user_data.email,
                subject=self.tm._("Verify your email please"),
                html_content=html,
            )
        except Exception as e:
            # self.user_repo.delete_user(user)
            logger.error(
                f"Unexpected error sending email to {user_data.email}. Error: {e}. Activation link: {activation_link}"
            )
            raise RuntimeError(self.tm._("Error sending email. Please try later."))

        return UserPublic.model_validate(user)
