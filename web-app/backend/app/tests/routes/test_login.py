from fastapi.testclient import TestClient
from sqlmodel import Session

from app.tests.utils.create_admin import create_admin_user


class TestLoginRoutes:
    """Тестирование авторизации.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/routes/test_login.py -s

    """

    def test_get_access_token(self, client: TestClient, session: Session) -> None:
        admin = create_admin_user(session, "password")
        login_data = {
            "username": admin.email,
            "password": "password",
        }
        url = client.app.url_path_for("login_access_token")  # type: ignore
        response = client.post(url, data=login_data)
        tokens = response.json()
        assert response.status_code == 200
        assert "access_token" in tokens
        assert tokens["access_token"]

    def test_get_access_token_incorrect_password(
        self, client: TestClient, session: Session
    ) -> None:
        admin = create_admin_user(session, "password")
        login_data = {
            "username": admin.email,
            "password": "incorrect",
        }
        url = client.app.url_path_for("login_access_token")  # type: ignore
        response = client.post(url, data=login_data)
        assert response.status_code == 400
