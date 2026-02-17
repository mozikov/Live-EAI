import uuid
from datetime import timedelta

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.factories.UserFactory import UserFactory
from app.infrastructure.security import create_access_token, get_password_hash
from app.tests.utils.admin_token import get_admin_token_headers
from app.tests.utils.create_admin import create_admin_user


class TestUserRoutes:
    """Тестирование активации пользователя.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/routes/test_user.py -s

    """

    def test_get_current_user(self, client: TestClient, session: Session) -> None:
        admin = create_admin_user(session, "password")
        headers = get_admin_token_headers(client, admin.email, "password")
        url = client.app.url_path_for("users_current_user")  # type: ignore

        response = client.get(url, headers=headers)
        assert response.status_code == 200
        result = response.json()
        assert "email" in result

    def test_activate_user_account(self, client: TestClient, session: Session) -> None:
        user_factory = UserFactory(session=session)
        user = user_factory.create(
            hashed_password=get_password_hash("password"), is_active=False
        )
        access_token_expires = timedelta(hours=24)
        token = create_access_token(str(user.id), expires_delta=access_token_expires)
        url = client.app.url_path_for("activate_user_account", token=token)  # type: ignore

        response = client.get(url)
        assert response.status_code == 200
        result = response.json()
        assert result["message"] == "Your account has been successfully activated!"
        session.refresh(user)
        assert user.is_active

    def test_activate_user_account_invalid_token(self, client: TestClient) -> None:
        invalid_token = "invalid.token.signature"
        url = client.app.url_path_for("activate_user_account", token=invalid_token)  # type: ignore

        response = client.get(url)
        assert response.status_code == 400
        result = response.json()
        assert result["detail"] == "Invalid or expired activation link"

    def test_activate_user_account_user_not_found(self, client: TestClient) -> None:
        fake_user_id = uuid.uuid4()
        access_token_expires = timedelta(hours=24)
        token = create_access_token(
            str(fake_user_id), expires_delta=access_token_expires
        )

        url = client.app.url_path_for("activate_user_account", token=token)  # type: ignore

        response = client.get(url)
        assert response.status_code == 404
        result = response.json()
        assert result["detail"] == "User not found"

    def test_activate_user_account_already_activated(
        self, client: TestClient, session: Session
    ) -> None:
        user_factory = UserFactory(session=session)
        user = user_factory.create(
            hashed_password=get_password_hash("password"), is_active=True
        )
        access_token_expires = timedelta(hours=24)
        token = create_access_token(str(user.id), expires_delta=access_token_expires)

        url = client.app.url_path_for("activate_user_account", token=token)  # type: ignore

        response = client.get(url)
        assert response.status_code == 400
        result = response.json()
        assert result["detail"] == "Account already activated"
