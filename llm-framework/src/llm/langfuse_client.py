"""
Модуль для интеграции LangFuse в проект.

Предоставляет функциональность для трейсинга LLM-запросов через LangFuse.
"""

import logging
from typing import Any

from langfuse import Langfuse
from langfuse.callback import CallbackHandler
from langfuse.decorators import langfuse_context

from src.config import settings

logger = logging.getLogger(__name__)


class LangfuseClient:
    """Клиент для работы с LangFuse."""

    _instance: "LangfuseClient | None" = None
    _langfuse: Langfuse | None = None
    _enabled: bool = False

    def __new__(cls) -> "LangfuseClient":
        """Singleton pattern для LangfuseClient."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        """Инициализирует LangFuse клиент."""
        if not settings.LANGFUSE_ENABLED:
            logger.warning("⚠️ LangFuse is disabled (LANGFUSE_ENABLED=false)")
            self._enabled = False
            return

        if not settings.LANGFUSE_PUBLIC_KEY or not settings.LANGFUSE_SECRET_KEY:
            logger.warning("⚠️ LangFuse keys are missing")
            self._enabled = False
            return

        try:
            host = settings.LANGFUSE_HOST or "http://localhost:3000"
            logger.info(f"Initializing LangFuse client with host: {host}")
            self._langfuse = Langfuse(
                public_key=settings.LANGFUSE_PUBLIC_KEY,
                secret_key=settings.LANGFUSE_SECRET_KEY,
                host=host,
            )
            self._enabled = True
            logger.info(f"✅ LangFuse client initialized successfully. Host: {host}")
        except Exception as e:
            # Если не удалось инициализировать, отключаем LangFuse
            logger.error(f"❌ Failed to initialize LangFuse client: {e}", exc_info=True)
            self._enabled = False

    def is_enabled(self) -> bool:
        """Проверяет, включен ли LangFuse."""
        return self._enabled

    def get_callback_handler(
        self,
        session_id: str | None = None,
        user_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> CallbackHandler | None:
        """
        Создает CallbackHandler для LangChain с заданными метаданными.

        Args:
            session_id: ID игровой сессии
            user_id: ID пользователя
            metadata: Дополнительные метаданные

        Returns:
            CallbackHandler или None, если LangFuse отключен
        """
        if not self._enabled or self._langfuse is None:
            return None

        return CallbackHandler(
            public_key=settings.LANGFUSE_PUBLIC_KEY,
            secret_key=settings.LANGFUSE_SECRET_KEY,
            host=settings.LANGFUSE_HOST or "http://localhost:3000",
            session_id=session_id,
            user_id=user_id,
            metadata=metadata or {},
        )

    def flush(self) -> None:
        """Отправляет все накопленные данные в LangFuse."""
        if self._enabled and self._langfuse is not None:
            try:
                self._langfuse.flush()
            except Exception:
                # Игнорируем ошибки при отправке
                pass

    def update_trace_metadata(
        self,
        session_id: str | None = None,
        user_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Обновляет метаданные текущего трейса.

        Args:
            session_id: ID игровой сессии
            user_id: ID пользователя
            metadata: Дополнительные метаданные
        """
        if not self._enabled:
            return

        try:
            if session_id:
                langfuse_context.update_current_trace(session_id=session_id)
            if user_id:
                langfuse_context.update_current_trace(user_id=user_id)
            if metadata:
                langfuse_context.update_current_trace(metadata=metadata)
        except Exception:
            # Игнорируем ошибки при обновлении метаданных
            pass


def get_langfuse_client() -> LangfuseClient:
    """Получает экземпляр LangfuseClient (singleton)."""
    return LangfuseClient()


