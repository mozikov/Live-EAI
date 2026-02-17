from fastapi import Depends
from sqlmodel import Session

from app.factories.game_config_emotion_factory import GameConfigEmotionFactory
from app.factories.game_config_factory import GameConfigFactory
from app.factories.game_factory import GameFactory
from app.factories.game_strategy_factory import GameStrategyFactory
from app.factories.game_translation_factory import GameTranslationFactory
from app.factories.permission_factory import PermissionFactory
from app.factories.role_factory import RoleFactory
from app.factories.UserFactory import UserFactory
from app.infrastructure.db import (
    SessionDb,
    get_db,
)
from app.repositories.user_repository import UserRepository
from app.services.games.game_config_service import GameConfigService
from app.services.mailer import Mailer


def get_user_factory(session: Session = SessionDb) -> UserFactory:
    return UserFactory(session)


def get_game_factory(session: Session = SessionDb) -> GameFactory:
    return GameFactory(session)


def get_game_strategy_factory(session: Session = SessionDb) -> GameStrategyFactory:
    return GameStrategyFactory(session)


def get_permission_factory(session: Session = SessionDb) -> PermissionFactory:
    return PermissionFactory(session)


def get_role_factory(session: Session = SessionDb) -> RoleFactory:
    return RoleFactory(session)


def get_game_config_factory(session: Session = SessionDb) -> GameConfigFactory:
    return GameConfigFactory(session)


def get_game_config_service(session: Session = Depends(get_db)) -> GameConfigService:
    return GameConfigService(session)


def get_game_config_emotion_factory(
    session: Session = SessionDb,
) -> GameConfigEmotionFactory:
    return GameConfigEmotionFactory(session)


def get_mail_service() -> Mailer:
    return Mailer()


def get_user_repository(session: Session = SessionDb) -> UserRepository:
    return UserRepository(session)


def get_translation_factory(session: Session = SessionDb) -> GameTranslationFactory:
    return GameTranslationFactory(session)
