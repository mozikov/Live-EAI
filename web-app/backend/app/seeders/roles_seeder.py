from app.enums.role_enum import RoleEnum
from app.infrastructure.depends import get_permission_factory, get_role_factory


def roles_seeder() -> None:
    permission_factory = get_permission_factory()
    role_factory = get_role_factory()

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

    role_factory.create(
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

    role_factory.create(name=RoleEnum.USER.value, permissions=[view_games])
