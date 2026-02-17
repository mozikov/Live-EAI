import uuid

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.models.permission.permission_table import Permission

from .permission_factory_arguments import KwargsArguments


class PermissionFactory:
    def __init__(self, session: Session | None = None):
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> Permission:
        return Permission(
            id=kwargs.get("id", uuid.uuid4()),
            name=kwargs.get("name", self.fake.word()),
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> Permission:
        permission = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.add(permission)
        self.session.commit()

        return permission

    def build_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[Permission]:
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[Permission]:
        permissions = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(permissions)
        self.session.commit()

        return permissions
