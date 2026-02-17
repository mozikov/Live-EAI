from app.infrastructure.security import verify_password
from app.models.user.user_table import User
from app.repositories.user_repository import UserRepository
from app.services.user.credentials_dto import UserCredentialsDto


class UserAuthenticateService:
    def __init__(
        self,
        credentials: UserCredentialsDto,
        user_repo: UserRepository,
    ):
        self.credentials = credentials
        self.user_repository = user_repo

    def authenticate(self) -> User | None:
        user = self.user_repository.get_user_by_email(self.credentials.email)

        if not user:
            return None

        if not verify_password(self.credentials.password, user.hashed_password):
            return None

        return user
