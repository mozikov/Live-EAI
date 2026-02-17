from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from sqlmodel import Session, SQLModel

T = TypeVar("T", bound=SQLModel)


class RepositoryAbstract(ABC, Generic[T]):
    def __init__(self, session: Session):
        self.session = session

    @abstractmethod
    def get_all(self) -> list[T]:
        pass

    @abstractmethod
    def get_by_id(self, id: uuid.UUID) -> SQLModel | None:
        pass
