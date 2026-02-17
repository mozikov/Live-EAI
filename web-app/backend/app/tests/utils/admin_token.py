from fastapi.testclient import TestClient


def get_admin_token_headers(
    client: TestClient,
    username: str,
    password: str,
) -> dict[str, str]:
    login_data = {
        "username": username,
        "password": password,
    }
    url = client.app.url_path_for("login_access_token")  # type: ignore
    req = client.post(url, data=login_data)
    tokens = req.json()
    access_token = tokens["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    return headers
