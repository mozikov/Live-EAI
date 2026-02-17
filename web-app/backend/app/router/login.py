import uuid
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.infrastructure.config import settings
from app.infrastructure.db import get_user_repository
from app.infrastructure.logging_config import logger
from app.infrastructure.security import create_access_token, get_token_payload
from app.models.token import Token
from app.repositories.user_repository import UserRepository
from app.services.translation_manager import TranslationManager
from app.services.user.authenticate_service import UserAuthenticateService
from app.services.user.credentials_dto import UserCredentialsDto

router = APIRouter()


@router.post("/login/access-token", name="login_access_token")
async def login_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    tm: Annotated[TranslationManager, Depends()],
    user_repo: UserRepository = Depends(get_user_repository),
) -> Token:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    Credentials = UserCredentialsDto(
        email=form_data.username,
        password=form_data.password,
    )
    auth_service = UserAuthenticateService(credentials=Credentials, user_repo=user_repo)

    user = auth_service.authenticate()

    if not user:
        raise HTTPException(status_code=400, detail=tm._("Incorrect email or password"))

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail=tm._("Email not confirmed. Please verify your email address."),
        )

    if not user.is_agreed:
        raise HTTPException(
            status_code=403,
            detail=tm._(
                "Consent to use the service in accordance with the application rules has not been given"
            ),
        )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    token = create_access_token(
        user.id,
        expires_delta=access_token_expires,
    )
    logger.info(f"access token created {token} for user {user.id}")

    return Token(access_token=token)


@router.get("/activate/{token}", name="activate_user_account")
async def activate_user_account(
    token: str,
    tm: Annotated[TranslationManager, Depends()],
    user_repo: UserRepository = Depends(get_user_repository),
) -> dict[str, str]:
    try:
        token_data = get_token_payload(token, tm)
        user_id = uuid.UUID(token_data.sub)
    except Exception as e:
        logger.error(f"token payload {token} Error processing token: {e}")
        raise HTTPException(
            status_code=400, detail=tm._("Invalid or expired activation link")
        )

    user = user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=tm._("User not found"))

    if user.is_active:
        raise HTTPException(status_code=400, detail=tm._("Account already activated"))

    user_repo.active_user(user)

    return {"message": tm._("Your account has been successfully activated!")}
