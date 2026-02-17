from sqlmodel import Session

from app.enums.games_enum import GamesEnum
from app.factories.game_config_emotion_factory import GameConfigEmotionFactory
from app.factories.game_config_factory import GameConfigFactory
from app.factories.game_factory import GameFactory
from app.factories.game_translation_factory import GameTranslationFactory
from app.models.game.game_config_create import GameConfigCreate
from app.models.game.game_config_emotion_create import GameConfigEmotionCreate
from app.models.game.game_config_emotion_update import GameConfigEmotionUpdate
from app.models.game.game_config_update import GameConfigUpdate
from app.models.game.game_translation import GameTranslation
from app.models.game.game_translation_create import GameTranslationCreate
from app.models.game.game_translation_update import GameTranslationUpdate
from app.models.game.game_update import GameUpdate
from app.repositories.game_repository import GameRepository


class TestGameRepository:
    """Тестирование CRUD моделей игры.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/services/test_game_repository.py -s

    """

    def test_get_all(self, session: Session) -> None:
        game_factory = GameFactory(session=session)
        game_factory.create(name=GamesEnum.PRISONER)
        game_factory.create(name=GamesEnum.BOS)
        game_repo = GameRepository(session)
        games = game_repo.get_all()

        assert len(games) == 2
        assert games[0].name == GamesEnum.PRISONER
        assert games[1].name == GamesEnum.BOS

    def test_get_by_id(self, session: Session) -> None:
        game_factory = GameFactory(session=session)
        game = game_factory.create(name=GamesEnum.PRISONER)
        game_repo = GameRepository(session)
        found_game = game_repo.get_by_id(game.id)

        assert found_game is not None
        assert found_game.id == game.id

    def test_get_by_name(self, session: Session) -> None:
        game_factory = GameFactory(session=session)
        game_factory.create(name=GamesEnum.PRISONER)
        game_repo = GameRepository(session)
        found_game = game_repo.get_by_name(GamesEnum.PRISONER)

        assert found_game is not None
        assert found_game.name == GamesEnum.PRISONER

    def test_get_by_least_played_config(self, session: Session) -> None:
        game_factory = GameFactory(session=session)
        game_config_factory = GameConfigFactory(session=session)
        game1 = game_factory.create(name=GamesEnum.PRISONER)
        game2 = game_factory.create(name=GamesEnum.BOS)
        game_config_factory.create(game_id=game1.id, games_played=5)
        game_config_factory.create(game_id=game2.id, games_played=2)
        game_repo = GameRepository(session)
        least_played_game = game_repo.get_by_least_played_config()

        assert least_played_game is not None
        assert least_played_game.name == GamesEnum.BOS

    def test_get_config_by_id(self, session: Session) -> None:
        game_config_factory = GameConfigFactory(session=session)
        config = game_config_factory.create()
        game_repo = GameRepository(session)
        found_config = game_repo.get_config_by_id(config.id)

        assert found_config is not None
        assert found_config.id == config.id

    def test_get_emotion_by_id(self, session: Session) -> None:
        emotion_factory = GameConfigEmotionFactory(session=session)
        emotion = emotion_factory.create()
        game_repo = GameRepository(session)
        found_emotion = game_repo.get_emotion_by_id(emotion.id)

        assert found_emotion is not None
        assert found_emotion.id == emotion.id

    def test_update_game(self, session: Session) -> None:
        game_factory = GameFactory(session=session)
        game = game_factory.create(name=GamesEnum.PRISONER)
        game_repo = GameRepository(session)
        game_update = GameUpdate(name=GamesEnum.BOS)
        updated_game = game_repo.update(game, obj_in=game_update)

        assert updated_game.name == GamesEnum.BOS

    def test_create_config(self, session: Session) -> None:
        game_repo = GameRepository(session)
        game_factory = GameFactory(session=session)
        game = game_factory.create()
        game_config_create = GameConfigCreate(
            n_steps=10,
            need_check_emotions=True,
            need_demonstrate_emotions=False,
            memorize_seen_emotions=True,
            memorize_demonstrated_emotions=False,
            games_played_limit=30,
        )
        new_config = game_repo.create_config(game, obj_in=game_config_create)

        assert new_config.game_id == game.id
        assert new_config.games_played_limit == 30

    def test_update_config(self, session: Session) -> None:
        game_config_factory = GameConfigFactory(session=session)
        config = game_config_factory.create(games_played_limit=3)

        game_config_update = GameConfigUpdate(games_played_limit=5)
        game_repo = GameRepository(session)
        updated_config = game_repo.update_config(config, obj_in=game_config_update)

        assert updated_config.games_played_limit == 5

    def test_delete_config(self, session: Session) -> None:
        game_config_factory = GameConfigFactory(session=session)
        config = game_config_factory.create()

        game_repo = GameRepository(session)
        game_repo.delete_config(config)
        found_config = game_repo.get_config_by_id(config.id)

        assert found_config is None

    def test_create_emotion(self, session: Session) -> None:
        game_config_factory = GameConfigFactory(session=session)
        config = game_config_factory.create()
        game_repo = GameRepository(session)
        game_config_create_emotion = GameConfigEmotionCreate(
            emotion_a="new emotion title",
            emotion_b="emotion_b title",
            prompt="new emotion prompt",
            games_played_limit=10,
        )
        new_emotion = game_repo.create_emotion(
            config, obj_in=game_config_create_emotion
        )

        assert new_emotion.game_config_id == config.id
        assert new_emotion.games_played_limit == 10

    def test_update_emotion(self, session: Session) -> None:
        emotion_factory = GameConfigEmotionFactory(session=session)
        emotion = emotion_factory.create(emotion_a="emotion title")

        update_emotion = GameConfigEmotionUpdate(emotion_a="new emotion title")
        game_repo = GameRepository(session)
        updated_emotion = game_repo.update_emotion(emotion, obj_in=update_emotion)

        assert updated_emotion.emotion_a == "new emotion title"

    def test_delete_emotion(self, session: Session) -> None:
        emotion_factory = GameConfigEmotionFactory(session=session)
        emotion = emotion_factory.create()

        game_repo = GameRepository(session)
        game_repo.delete_emotion(emotion)

        found_emotion = game_repo.get_emotion_by_id(emotion.id)
        assert found_emotion is None

    def test_get_least_played_config(self, session: Session) -> None:
        game_config_factory = GameConfigFactory(session=session)
        game_factory = GameFactory(session=session)
        game_config_factory = GameConfigFactory(session=session)
        game = game_factory.create(name=GamesEnum.PRISONER)

        game_config_factory.create(
            game_id=game.id, games_played=5, games_played_limit=10
        )
        game_config_factory.create(
            game_id=game.id, games_played=3, games_played_limit=10
        )

        game_repo = GameRepository(session)
        least_played_config = game_repo.get_least_played_config(game_id=game.id)

        assert least_played_config is not None
        assert least_played_config.games_played == 3

    def test_get_least_played_config_emotion(self, session: Session) -> None:
        emotion_factory = GameConfigEmotionFactory(session=session)
        game_config_factory = GameConfigFactory(session=session)
        config = game_config_factory.create(games_played=5, games_played_limit=10)
        emotion_factory.create(
            game_config_id=config.id, games_played=5, games_played_limit=10
        )
        emotion_factory.create(
            game_config_id=config.id, games_played=2, games_played_limit=10
        )

        game_repo = GameRepository(session)
        least_played_emotion = game_repo.get_least_played_config_emotion(config.id)

        assert least_played_emotion is not None
        assert least_played_emotion.games_played == 2

    def test_create_translation(self, session: Session) -> None:
        game_factory = GameFactory(session=session)
        game = game_factory.create()
        game_translation_create = GameTranslationCreate(
            language="en",
            title="Test Game",
            description="This is a test description",
        )

        game_repo = GameRepository(session)
        new_translation = game_repo.create_translation(
            game, obj_in=game_translation_create
        )

        assert new_translation.game_id == game.id
        assert new_translation.language == "en"
        assert new_translation.title == "Test Game"
        assert new_translation.description == "This is a test description"

    def test_update_translation(self, session: Session) -> None:
        game_translation_factory = GameTranslationFactory(session=session)
        translation = game_translation_factory.create(
            language="en", title="Original Title", description="Original Description"
        )

        game_translation_update = GameTranslationUpdate(
            title="Updated Title", description="Updated Description"
        )

        game_repo = GameRepository(session)
        updated_translation = game_repo.update_translation(
            translation, obj_in=game_translation_update
        )

        assert updated_translation.title == "Updated Title"
        assert updated_translation.description == "Updated Description"

    def test_delete_translation(self, session: Session) -> None:
        game_translation_factory = GameTranslationFactory(session=session)
        translation = game_translation_factory.create()

        game_repo = GameRepository(session)
        game_repo.delete_translation(translation)

        found_translation = session.get(GameTranslation, translation.id)

        assert found_translation is None
