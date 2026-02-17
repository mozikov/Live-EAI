from fastapi import APIRouter, Depends, HTTPException, status

from app.infrastructure.db import get_user_repository
from app.infrastructure.depends import get_mail_service
from app.infrastructure.security import CurrentUser
from app.models.user.user_create import UserCreate
from app.models.user.user_public import UserPublic
from app.models.user.user_resend_activation import UserResendActivation
from app.repositories.user_repository import UserRepository
from app.services.mailer import Mailer
from app.use_cases.user.create_user import CreateUserUseCase
from app.use_cases.user.resend_activation import ResendActivationUseCase

router = APIRouter()


@router.post(
    "/",
    name="users_create_user",
    status_code=status.HTTP_201_CREATED,
    description="Creates a new user",
)
def create_user(
    user_data: UserCreate,
    user_repo: UserRepository = Depends(get_user_repository),
    mailer: Mailer = Depends(get_mail_service),
) -> None:
    handler = CreateUserUseCase(user_repo, mailer)
    try:
        handler.execute(user_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/resend-activation",
    name="users_resend_activation",
    status_code=status.HTTP_200_OK,
    description="Resends the activation email to the user",
)
def resend_activation_email(
    email_data: UserResendActivation,
    user_repo: UserRepository = Depends(get_user_repository),
    mailer: Mailer = Depends(get_mail_service),
) -> None:
    handler = ResendActivationUseCase(user_repo, mailer)
    try:
        handler.execute(email_data.email)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/current-user", name="users_current_user", response_model=UserPublic)
def current_user(current_user: CurrentUser) -> UserPublic:
    return UserPublic.model_validate(current_user)
