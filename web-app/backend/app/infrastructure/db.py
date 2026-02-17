from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import MetaData
from sqlmodel import Session, create_engine

from app.infrastructure.config import settings
from app.repositories.game_repository import GameRepository
from app.repositories.game_session_repository import GameSessionRepository
from app.repositories.user_repository import UserRepository

engine = create_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    pool_size=settings.ALCHEMY_POOL_SIZE,
    pool_timeout=settings.ALCHEMY_POOL_TIMEOUT,
    pool_recycle=settings.ALCHEMY_POOL_RECYCLE,
    max_overflow=settings.ALCHEMY_MAX_OVERFLOW,
    echo=False,
)


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def drop_all_tables() -> None:
    meta = MetaData()
    meta.reflect(engine)
    meta.drop_all(engine)


def get_user_repository(
    session: Session = Depends(get_db),
) -> UserRepository:
    return UserRepository(session)


def get_game_repository(
    session: Session = Depends(get_db),
) -> GameRepository:
    return GameRepository(session)


def get_game_session_repository(
    session: Session = Depends(get_db),
) -> GameSessionRepository:
    return GameSessionRepository(session)


SessionDb = next(get_db())
SessionDep = Annotated[Session, Depends(get_db)]
