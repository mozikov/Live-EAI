import uuid

from sqlalchemy import Sequence, String, cast, func
from sqlalchemy.dialects.postgresql import aggregate_order_by
from sqlmodel import select

from app.enums.games_enum import GamesEnum
from app.models.game.game_config_create import GameConfigCreate
from app.models.game.game_config_emotion_create import GameConfigEmotionCreate
from app.models.game.game_config_emotion_table import GameConfigEmotion
from app.models.game.game_config_emotion_update import GameConfigEmotionUpdate
from app.models.game.game_config_table import GameConfig
from app.models.game.game_config_update import GameConfigUpdate
from app.models.game.game_public import GamePublic
from app.models.game.game_round_table import GameRound
from app.models.game.game_session_table import GameSession
from app.models.game.game_table import Game
from app.models.game.game_translation import GameTranslation
from app.models.game.game_translation_create import GameTranslationCreate
from app.models.game.game_translation_update import GameTranslationUpdate
from app.models.game.game_update import GameUpdate
from app.models.user.user_table import User
from app.repositories.repository import RepositoryAbstract


class GameRepository(RepositoryAbstract[Game]):
    def get_all(self) -> list[Game]:
        statement = select(Game)
        games = list(self.session.exec(statement).all())

        return games

    def get_all_with_translations(self, language: str) -> list[GamePublic]:
        statement = (
            select(Game, GameTranslation)
            .join(GameTranslation, isouter=True)
            .where(GameTranslation.language == language)
            .order_by(cast(Game.id, String))
        )
        results = self.session.exec(statement)
        games_public = []
        for game, translation in results:
            games_public.append(
                GamePublic(
                    id=game.id,
                    name=game.name,
                    title=translation.title,
                    description=translation.description,
                )
            )

        return games_public

    def get_by_id(self, id: uuid.UUID) -> Game | None:
        return self.session.get(Game, id)

    def get_by_id_with_translation(self, id: uuid.UUID, language: str) -> Game | None:
        statement = (
            select(Game, GameTranslation.title, GameTranslation.description)
            .join(GameTranslation)
            .where(Game.id == id, GameTranslation.language == language)
        )
        result = self.session.exec(statement).first()

        if not result:
            return None

        game, title, description = result

        return game

    def get_by_name(self, game: GamesEnum) -> Game | None:
        statement = select(Game).where(Game.name == game)

        return self.session.exec(statement).first()

    def get_by_least_played_config(self) -> Game | None:
        return self.session.exec(
            select(Game).join(GameConfig).order_by(GameConfig.games_played.asc())  # type: ignore
        ).first()

    def get_config_by_id(self, id: uuid.UUID) -> GameConfig | None:
        return self.session.get(GameConfig, id)

    def get_emotion_by_id(self, id: uuid.UUID) -> GameConfigEmotion | None:
        return self.session.get(GameConfigEmotion, id)

    def update(self, db_obj: Game, obj_in: GameUpdate) -> Game:
        obj_data = obj_in.model_dump(exclude_unset=True)

        db_obj.sqlmodel_update(obj_data)
        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)

        return db_obj

    def create_config(self, game: Game, obj_in: GameConfigCreate) -> GameConfig:
        game_config = GameConfig.model_validate(obj_in, update={"game_id": game.id})
        game_config.game = game
        self.session.add(game_config)
        self.session.commit()

        return game_config

    def update_config(self, db_obj: GameConfig, obj_in: GameConfigUpdate) -> GameConfig:
        obj_data = obj_in.model_dump(exclude_unset=True)

        db_obj.sqlmodel_update(obj_data)
        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)

        return db_obj

    def delete_config(self, config: GameConfig) -> None:
        self.session.delete(config)
        self.session.commit()

        return None

    def create_emotion(
        self, game_config: GameConfig, obj_in: GameConfigEmotionCreate
    ) -> GameConfigEmotion:
        game_config_emotion = GameConfigEmotion.model_validate(
            obj_in, update={"game_config_id": game_config.id}
        )
        game_config_emotion.config = game_config
        self.session.add(game_config_emotion)
        self.session.commit()

        return game_config_emotion

    def update_emotion(
        self, db_obj: GameConfigEmotion, obj_in: GameConfigEmotionUpdate
    ) -> GameConfigEmotion:
        obj_data = obj_in.model_dump(exclude_unset=True)

        db_obj.sqlmodel_update(obj_data)
        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)

        return db_obj

    def delete_emotion(self, emotion: GameConfigEmotion) -> None:
        self.session.delete(emotion)
        self.session.commit()

        return None

    def get_least_played_config(self, game_id: uuid.UUID) -> GameConfig | None:
        return self.session.exec(
            select(GameConfig)
            .where(GameConfig.game_id == game_id)
            .where(GameConfig.games_played < GameConfig.games_played_limit)
            .order_by(GameConfig.games_played.asc())  # type: ignore
        ).first()

    def get_least_played_config_emotion(
        self, config_id: uuid.UUID
    ) -> GameConfigEmotion | None:
        return self.session.exec(
            select(GameConfigEmotion)
            .where(GameConfigEmotion.game_config_id == config_id)
            .where(
                GameConfigEmotion.games_played < GameConfigEmotion.games_played_limit
            )
            .order_by(GameConfigEmotion.games_played.asc())  # type: ignore
        ).first()

    def get_translation_by_id(self, id: uuid.UUID) -> GameTranslation | None:
        return self.session.get(GameTranslation, id)

    def create_translation(
        self, game: Game, obj_in: GameTranslationCreate
    ) -> GameTranslation:
        game_translation = GameTranslation.model_validate(
            obj_in, update={"game_id": game.id}
        )
        game_translation.game = game
        self.session.add(game_translation)
        self.session.commit()

        return game_translation

    def update_translation(
        self, db_obj: GameTranslation, obj_in: GameTranslationUpdate
    ) -> GameTranslation:
        obj_data = obj_in.model_dump(exclude_unset=True)

        db_obj.sqlmodel_update(obj_data)
        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)

        return db_obj

    def delete_translation(self, translation: GameTranslation) -> None:
        self.session.delete(translation)
        self.session.commit()

        return None

    def get_game_session_rounds(self, session_id: uuid.UUID) -> list[GameRound]:
        statement = select(GameRound).where(GameRound.game_session_id == session_id)

        return list(self.session.exec(statement).all())

    def refresh_game_session_round_object(self, game_round: GameRound) -> None:
        self.session.refresh(game_round)

    def debug_game(
        self,
    ) -> Sequence:
        """Ручка для дебага. Просмотр активных игр.

        Returns:
            Any: _description_
        """
        player_a_cte = (
            select(
                User.id,
                User.email,
            )
        ).cte("player_a_cte")

        player_b_cte = (
            select(
                User.id,
                User.email,
            )
        ).cte("player_b_cte")

        stmt = (
            select(
                Game.name,
                player_a_cte.c.email.label("player_a_email"),
                player_b_cte.c.email.label("player_b_email"),
                GameSession.game_ws_id,
                GameSession.player_a_id,
                GameSession.player_b_id,
                GameSession.start_time,
                GameSession.end_time,
                func.jsonb_agg(
                    aggregate_order_by(
                        func.jsonb_build_object(
                            "id",
                            GameRound.id,
                            "round_number",
                            GameRound.round_number,
                            "playerA_strategy",
                            GameRound.playerA_strategy,
                            "playerB_strategy",
                            GameRound.playerB_strategy,
                        ),
                        GameRound.round_number.asc(),  # type: ignore
                    )
                ).label("rounds"),
            )
            .select_from(
                GameSession,
            )
            .join(
                GameRound,
                GameRound.game_session_id == GameSession.id,
            )
            .join(
                Game,
                Game.id == GameSession.game_id,
            )
            .join(
                player_a_cte,
                player_a_cte.c.id == GameSession.player_a_id,
            )
            .join(
                player_b_cte,
                player_b_cte.c.id == GameSession.player_b_id,
            )
            .group_by(
                Game.name,
                player_a_cte.c.email,
                player_b_cte.c.email,
                GameSession.id,
            )
            .order_by(
                GameSession.start_time.desc(),  # type: ignore
            )
        )
        return self.session.exec(stmt)  # type: ignore
