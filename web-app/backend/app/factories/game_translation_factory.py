import uuid

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.enums.games_enum import GamesEnum
from app.factories.game_factory import GameFactory
from app.factories.game_translation_factory_arguments import KwargsArguments
from app.models.game.game_translation import GameTranslation
from app.repositories.game_repository import GameRepository


class GameTranslationFactory:
    def __init__(self, session: Session | None = None):
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> GameTranslation:
        game_id = kwargs.get("game_id")
        if game_id is None:
            game_id = self._get_game_id()

        return GameTranslation(
            id=kwargs.get("id", uuid.uuid4()),
            game_id=game_id,
            language=kwargs.get("language", self.fake.word()),
            title=kwargs.get("title", self.fake.word()),
            description=kwargs.get("description", self.fake.text()),
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> GameTranslation:
        game_translation = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.add(game_translation)
        self.session.commit()

        return game_translation

    def build_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameTranslation]:
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameTranslation]:
        game_translations = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(game_translations)
        self.session.commit()

        return game_translations

    def _get_game_id(self) -> uuid.UUID:
        if self.session is None:
            raise RuntimeError("No session provided.")

        game_repo = GameRepository(self.session)
        game = game_repo.get_by_name(GamesEnum.PRISONER)

        if game is None:
            game_factory = GameFactory(self.session)
            game = game_factory.create(name=GamesEnum.PRISONER)

        return game.id
