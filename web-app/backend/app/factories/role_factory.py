import uuid

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.models.permission.role_table import Role

from .role_factory_arguments import KwargsArguments


class RoleFactory:
    def __init__(self, session: Session | None = None):
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> Role:
        return Role(
            id=kwargs.get("id", uuid.uuid4()),
            name=kwargs.get("name", self.fake.word()),
            permissions=kwargs.get("permissions", []),
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> Role:
        role = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.add(role)
        self.session.commit()

        return role

    def build_batch(self, size: int, **kwargs: Unpack[KwargsArguments]) -> list[Role]:
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(self, size: int, **kwargs: Unpack[KwargsArguments]) -> list[Role]:
        roles = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(roles)
        self.session.commit()

        return roles
