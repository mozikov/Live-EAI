import uuid

from sqlmodel import select

from app.models.game.game_round_table import GameRound
from app.models.game.game_session_table import GameSession
from app.repositories.repository import RepositoryAbstract


class GameSessionRepository(RepositoryAbstract[GameSession]):
    def get_all(self) -> list[GameSession]:
        statement = select(GameSession)

        return list(self.session.exec(statement).all())

    def get_by_id(self, id: uuid.UUID) -> GameSession | None:
        return self.session.get(GameSession, id)

    def get_by_token(self, token: str) -> GameSession | None:
        statement = select(GameSession).where(GameSession.game_ws_id == token)

        return self.session.exec(statement).first()

    def refresh_game_session_object(self, game_session: GameSession) -> None:
        self.session.refresh(game_session)

    def add_round(self, game_session: GameSession) -> None:
        pass

    def get_last_game_session_round(self, session_id: uuid.UUID) -> GameRound | None:
        statement = (
            select(GameRound)
            .where(GameRound.game_session_id == session_id)
            .order_by(GameRound.round_number.desc())  # type: ignore
            .limit(1)
        )
        result = self.session.exec(statement).first()

        return result
