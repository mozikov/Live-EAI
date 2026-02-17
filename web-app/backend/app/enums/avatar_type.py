from .base_enum import BaseEnum


class AvatarType(BaseEnum):
    """
    Перечисление для выбора типа аватара в игре.

    Атрибуты:
        MALE (str): Мужчина.
        FEMALE (str): Женщина.
        BOT (str): Бот.
    """

    MALE = "male"
    FEMALE = "female"
    BOT = "bot"
