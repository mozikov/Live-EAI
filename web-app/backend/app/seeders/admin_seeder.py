from app.enums.role_enum import RoleEnum
from app.infrastructure.config import settings
from app.infrastructure.depends import get_user_factory, get_user_repository
from app.infrastructure.security import get_password_hash


def admin_seeder() -> None:
    user_factory = get_user_factory()
    user_repository = get_user_repository()

    admin_role = user_repository.get_role_by_name(RoleEnum.ADMIN.value)
    if admin_role is None:
        raise RuntimeError("Role does not exist")

    user_factory.create(
        email=settings.FIRST_SUPERUSER,
        hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
        full_name="admin",
        is_active=True,
        is_agreed=True,
        roles=[admin_role],
    )
