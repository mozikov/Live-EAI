from sqlmodel import Session

from app.factories.role_factory import RoleFactory
from app.factories.UserFactory import UserFactory
from app.repositories.user_repository import UserRepository


class TestUserRepository:
    """Тестирование CRUD моделей пользователя.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/services/test_user_repository.py -s

    """

    def test_get_db_users(self, session: Session) -> None:
        user_factory = UserFactory(session=session)
        user = user_factory.build()
        full_name = user.full_name
        email = user.email
        user_factory.create(full_name=full_name)
        user_factory.create(email=email)
        user_repo = UserRepository(session)
        users = user_repo.get_all()

        assert len(users) == 2
        assert users[0].full_name == full_name
        assert users[1].email == email

    def test_get_user_by_email(self, session: Session) -> None:
        user_factory = UserFactory(session=session)
        email = "testuser@example.com"
        user_factory.create(email=email)
        user_repo = UserRepository(session)
        found_user = user_repo.get_user_by_email(email)

        assert found_user is not None
        assert found_user.email == email

    def test_get_user_by_id(self, session: Session) -> None:
        user_factory = UserFactory(session=session)
        user = user_factory.create()
        user_repo = UserRepository(session)
        found_user = user_repo.get_by_id(user.id)

        assert found_user is not None
        assert found_user.id == user.id

    def test_active_user(self, session: Session) -> None:
        user_factory = UserFactory(session=session)
        user = user_factory.create(is_active=False)
        user_repo = UserRepository(session)

        active_user = user_repo.active_user(user)
        assert active_user.is_active is True
        assert user.is_active is True

    def test_get_all_roles(self, session: Session) -> None:
        roles = ["Admin", "User"]
        role_factory = RoleFactory(session=session)
        role_factory.create(name=roles[0])
        role_factory.create(name=roles[1])
        role_repo = UserRepository(session)

        exists_roles = role_repo.get_all_roles()

        assert len(exists_roles) == 2
        for role in exists_roles:
            assert role.name in roles

    def test_get_role_by_name(self, session: Session) -> None:
        role_factory = RoleFactory(session=session)
        role_name = "Admin"
        role_factory.create(name=role_name)
        role_repo = UserRepository(session)

        found_role = role_repo.get_role_by_name(role_name)

        assert found_role is not None
        assert found_role.name == role_name

    def test_get_role_by_id(self, session: Session) -> None:
        role_factory = RoleFactory(session=session)
        role = role_factory.create(name="Admin")
        role_repo = UserRepository(session)

        found_role = role_repo.get_role_by_id(role.id)

        assert found_role is not None
        assert found_role.id == role.id
