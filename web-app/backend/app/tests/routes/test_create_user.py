from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.enums.role_enum import RoleEnum
from app.factories.role_factory import RoleFactory
from app.factories.UserFactory import UserFactory


class TestCreateUser:
    """Тестирование создания пользователя.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/routes/test_create_user.py -s

    """

    @pytest.fixture
    def setup_roles(self, session: Session) -> None:
        role_factory = RoleFactory(session=session)
        role_factory.create(name=RoleEnum.USER.value)

    def test_create_user_success(
        self,
        client: TestClient,
        setup_roles: Any,
    ) -> None:
        user_data = {
            "email": "test@example.com",
            "password": "strongpassword",
            "full_name": "Test User",
            "age": 25,
            "gender": "male",
            "is_agreed": True,
        }

        url = client.app.url_path_for("users_create_user")  # type: ignore
        response = client.post(url, json=user_data)

        assert response.status_code == 201

    def test_create_without_consent(
        self,
        client: TestClient,
        setup_roles: Any,
    ) -> None:
        user_data = {
            "email": "test@example.com",
            "password": "strongpassword",
            "full_name": "Test User",
            "age": 25,
            "gender": "male",
        }

        url = client.app.url_path_for("users_create_user")  # type: ignore
        response = client.post(url, json=user_data)

        assert response.status_code == 400
        assert (
            response.json()["detail"]
            == "Consent to use the service in accordance with the application rules has not been given"
        )

    def test_create_user_existing_email(
        self,
        session: Session,
        client: TestClient,
        setup_roles: Any,
    ) -> None:
        user_factory = UserFactory(session=session)
        email = "testuser@example.com"
        user_factory.create(email=email)
        user_data = {
            "email": email,
            "password": "strongpassword",
            "full_name": "Test User",
            "age": 25,
            "gender": "male",
        }

        url = client.app.url_path_for("users_create_user")  # type: ignore
        response = client.post(url, json=user_data)

        assert response.status_code == 400
        assert response.json()["detail"] == "A user with this email already exists"

    def test_create_user_with_empty_full_name(
        self,
        client: TestClient,
        setup_roles: Any,
    ) -> None:
        user_data = {
            "email": "test@example.com",
            "password": "strongpassword",
            "full_name": "",
            "age": 25,
            "gender": "male",
        }

        url = client.app.url_path_for("users_create_user")  # type: ignore
        response = client.post(url, json=user_data)

        assert response.status_code == 422
        error_detail = response.json()["detail"]
        assert len(error_detail) > 0
        assert error_detail[0]["loc"] == ["body", "full_name"]
        assert error_detail[0]["msg"] == "Value error, Full name must not be empty"
        assert error_detail[0]["type"] == "value_error"
