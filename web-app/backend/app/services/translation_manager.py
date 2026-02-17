from pathlib import Path
from typing import Optional

from babel.support import NullTranslations, Translations


class TranslationManager:
    _instance: Optional["TranslationManager"] = None
    _translations: dict[str, Translations | NullTranslations]
    _default_locale: str
    _translations_dir: Path
    _current_locale: str = "en"

    def __new__(cls) -> "TranslationManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._translations = {}
            cls._instance._default_locale = "en"
            cls._instance._translations_dir = (
                Path(__file__).parent.parent / "translations"
            )

        return cls._instance

    def get_translation(self, locale: str) -> Translations | NullTranslations:
        if locale not in self._translations:
            try:
                self._translations[locale] = Translations.load(
                    dirname=self._translations_dir, locales=locale
                )
            except FileNotFoundError:
                self._translations[locale] = Translations.load(
                    dirname=self._translations_dir, locales=self._default_locale
                )

        return self._translations[locale]

    def set_default_locale(self, locale: str) -> None:
        self._default_locale = locale

    def get_default_locale(self) -> str:
        return self._default_locale

    def set_locale(self, locale: str) -> None:
        self._current_locale = locale

    def get_locale(self) -> str:
        return self._current_locale

    def _(self, message: str) -> str:
        locale = self._current_locale or self._default_locale
        translation = self.get_translation(locale)

        return translation.gettext(message)
