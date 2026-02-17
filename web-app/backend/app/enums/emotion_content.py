import os
import random
from typing import TYPE_CHECKING
from urllib.parse import urljoin

from app.infrastructure.config import settings
from app.infrastructure.logging_config import logger

from .base_enum import BaseEnum

if TYPE_CHECKING:
    from app.services.game_manager import GameManager


class EmotionContent(BaseEnum):
    """
    Перечисление для выбора типа содержимого эмоции в игре.

    Атрибуты:
        TEXT (str): Текст.
        AUDIO (str): Аудио.
        VIDEO (str): Видео.
    """

    TEXT = "text"
    AUDIO = "audio"
    VIDEO = "video"

    @staticmethod
    def get_emotion_content(game_manager: "GameManager") -> list[dict[str, str]]:
        """
        Возвращает случйоно выбранный контент для из статической директории для эмоции

        Returns:
            list[dict[str, str]]: Содержимое эмоции.
                - TEXT: текст
                - AUDIO: аудио
                - VIDEO: видео
        """
        emotion_type = game_manager.get_emotion_content().value
        emotion_name = game_manager.get_emotion_name()
        logger.info(
            f"get emotion content type: {emotion_type}"
            f" get emotion content name: {emotion_name}"
        )

        if emotion_type == EmotionContent.TEXT.value:
            return [{"type": "text", "content": emotion_name}]

        static_path = os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "..",
            "static",
            emotion_type,
            emotion_name,
        )
        base_url = settings.FRONTEND_HOST.rstrip("/")

        if not os.path.exists(static_path) or not os.path.isdir(static_path):
            logger.error(f"get emotion content: {static_path} does not exist")
            return []

        files = [
            f
            for f in os.listdir(static_path)
            if f.lower().endswith((".mp4", ".avi", ".mov", ".mkv", ".mp3", ".wav"))
        ]
        if not files:
            logger.error("get emotion content: files not found")
            return []

        selected_file = random.choice(files)
        file_url = urljoin(
            base_url, f"/static/{emotion_type}/{emotion_name}/{selected_file}"
        )
        logger.info(
            f"get emotion content selected file: {selected_file}"
            f" get emotion content file url: {file_url}"
        )

        return [{"type": emotion_type, "content": file_url}]
