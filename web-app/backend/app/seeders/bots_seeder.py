from app.infrastructure.depends import get_user_factory


def bots_seeder() -> None:
    user_factory = get_user_factory()
    user_factory.create(
        email="openai@agent.dev",
        full_name="openai",
        is_active=True,
    )
