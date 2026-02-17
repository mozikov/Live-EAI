from sqlmodel import Session

from app.enums.role_enum import RoleEnum
from app.factories.permission_factory import PermissionFactory
from app.factories.role_factory import RoleFactory
from app.factories.UserFactory import UserFactory
from app.infrastructure.security import get_password_hash
from app.models.user.user_table import User


def create_admin_user(session: Session, password: str) -> User:
    user_factory = UserFactory(session=session)
    permission_factory = PermissionFactory(session=session)
    role_factory = RoleFactory(session=session)

    # user permissions
    view_users = permission_factory.create(name="view users")
    create_users = permission_factory.create(name="create users")
    edit_users = permission_factory.create(name="edit users")
    delete_users = permission_factory.create(name="delete users")

    # game permissions
    view_games = permission_factory.create(name="view games")
    create_games = permission_factory.create(name="create games")
    edit_games = permission_factory.create(name="edit games")
    delete_games = permission_factory.create(name="delete games")

    admin_role = role_factory.create(
        name=RoleEnum.ADMIN.value,
        permissions=[
            view_users,
            create_users,
            edit_users,
            delete_users,
            view_games,
            create_games,
            edit_games,
            delete_games,
        ],
    )

    return user_factory.create(
        hashed_password=get_password_hash(password),
        is_active=True,
        is_agreed=True,
        roles=[admin_role],
    )
