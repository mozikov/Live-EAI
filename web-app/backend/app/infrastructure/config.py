import secrets
from typing import Annotated, Any

from pydantic import AnyUrl, BeforeValidator, computed_field
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums.env_enum import EnvEnum
from app.enums.opponent_type import OpponentType


def parse_cors(v: Any) -> list[str] | str:
    if isinstance(v, str) and not v.startswith("["):
        return [i.strip() for i in v.split(",")]
    elif isinstance(v, list | str):
        return v
    raise ValueError(v)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore",
    )
    ENVIRONMENT: EnvEnum
    JWT_SECRET_KEY: str = secrets.token_urlsafe(32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = (
        60 * 24 * 8
    )  # 60 minutes * 24 hours * 8 days = 8 days

    FRONTEND_HOST: str = "http://localhost"
    BACKEND_CORS_ORIGINS: Annotated[
        list[AnyUrl] | str, BeforeValidator(parse_cors)
    ] = []

    POSTGRES_SERVER: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = ""
    POSTGRES_TEST_DB: str = ""
    ALCHEMY_POOL_SIZE: int = 300
    ALCHEMY_POOL_TIMEOUT: int = 600
    ALCHEMY_POOL_RECYCLE: int = 18000
    ALCHEMY_MAX_OVERFLOW: int = 500

    REDIS_SERVER: str
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    SMTP_PORT: int = 587
    SMTP_HOST: str | None = None
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    EMAILS_FROM_EMAIL: str | None = None
    EMAILS_FROM_NAME: str | None = None
    EMAIL_SENDING_ENABLED: bool = True

    FIRST_SUPERUSER: str
    FIRST_SUPERUSER_PASSWORD: str
    PLAYER_WAIT_TIMEOUT: int = 10
    PLAYER_WAIT_TIMEOUT_LONG: int = 60
    AI_WAIT_TIMEOUT_FROM: int = 60
    AI_WAIT_TIMEOUT_TO: int = 180
    AGENT_OPENAI_URL: str = "http://llm-api:8000"
    USE_LLM_AGENT: bool = False
    LLM_MODEL_PROVIDER: str = "openrouter"
    LLM_MODEL_NAME: str = "openai/gpt-4o-mini"
    LLM_EMOTION_REASON: str = "simple"
    NEED_IMITATE_HUMAN: bool = False
    OPPONENT_TYPE: OpponentType = OpponentType.AI
    EMOTION_CONTENT: str

    # minio
    MINIO_INTERNAL_ENDPOINT: str
    MINIO_PUBLIC_ENDPOINT: str
    MINIO_SECURE: bool = False

    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    MINIO_BUCKET: str
    MINIO_PRESIGN_EXPIRES: int = 600  # seconds

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> MultiHostUrl:
        return MultiHostUrl.build(
            scheme="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_TEST_DATABASE_URI(self) -> MultiHostUrl:
        return MultiHostUrl.build(
            scheme="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_TEST_DB,
        )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def all_cors_origins(self) -> list[str]:
        return [str(origin).rstrip("/") for origin in self.BACKEND_CORS_ORIGINS] + [
            self.FRONTEND_HOST
        ]


settings = Settings()  # type: ignore
