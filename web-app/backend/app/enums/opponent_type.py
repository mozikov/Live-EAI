import random

from .base_enum import BaseEnum


class OpponentType(BaseEnum):
    """
    Перечисление для выбора типа соперника в игре.

    Атрибуты:
        AI (str): Игра против искусственного интеллекта.
        HUMAN (str): Игра против человека.
        ANY (str): Нет предпочтений, можно играть с любым.
    """

    AI = "ai"
    HUMAN = "human"
    ANY = "any"

    def get_wait_time(
        self,
        ai_wait_timeout_from: int,
        ai_wait_timeout_to: int,
        player_wait_timeout_long: int,
        player_wait_timeout: int,
        need_imitate_human: bool,
    ) -> int:
        """
        Возвращает значение интервала ожидания второго игрока.
        Если нужно имитировать человека, то возвращает случайные задержки

        Returns:
            int: Время ожидания в секундах.
                - AI: случайное значение от AI_WAIT_TIMEOUT_FROM до AI_WAIT_TIMEOUT_TO секунд
                - HUMAN: ждём человека (PLAYER_WAIT_TIMEOUT_LONG или интервал для AI)
                - ANY: ждём человека (PLAYER_WAIT_TIMEOUT), если не дождались — начинаем с ИИ.
                - если need_imitate_human: то используются интервалы для AI_WAIT_TIMEOUT_FROM AI_WAIT_TIMEOUT_TO.
        """
        match self:
            case OpponentType.AI:
                return random.randint(ai_wait_timeout_from, ai_wait_timeout_to)
            case OpponentType.HUMAN:
                wait_time = player_wait_timeout_long
                if need_imitate_human:
                    wait_time = random.randint(ai_wait_timeout_from, ai_wait_timeout_to)
                return wait_time
            case OpponentType.ANY:
                wait_time = player_wait_timeout
                if need_imitate_human:
                    wait_time = random.randint(ai_wait_timeout_from, ai_wait_timeout_to)
                return wait_time
            case _:
                return player_wait_timeout
