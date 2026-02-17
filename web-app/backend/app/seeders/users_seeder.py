from app.infrastructure.depends import get_user_factory


def users_seeder() -> None:
    user_factory = get_user_factory()
    user_factory.create_batch(10)
