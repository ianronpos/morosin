"""
Tests de /api/auth y de la validación del token.

Usa el usuario del seed: Tester (id 1, tester@gmail.com, contraseña seed_data.PASSWORD).
Cada petición del `client` hace rollback, así que no se puede crear un usuario y
luego hacer login con él: hay que usar los del seed.
"""
from datetime import timedelta
import logging

from fastapi.testclient import TestClient
import jwt
import pytest

from config import settings
from routers.auth import create_access_token
from .seed_data import PASSWORD, TESTER

logger = logging.getLogger(__name__)

TESTER_NAME = "Tester"
TESTER_EMAIL = "tester@gmail.com"


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# Login (JSON)
@pytest.mark.parametrize(
    "credentials", [
        {"user_name": TESTER_NAME, "password": PASSWORD},
        {"email": TESTER_EMAIL, "password": PASSWORD},
    ]
)
def test_login(client: TestClient, credentials: dict):
    response = client.post("/api/auth/login", json=credentials)

    assert response.status_code == 200

    body = response.json()
    assert body["token_type"] == "bearer"

    # The token belongs to Tester
    payload = jwt.decode(body["access_token"], settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == TESTER_NAME
    assert payload["id"] == TESTER
    assert "exp" in payload


@pytest.mark.parametrize(
    "credentials, expected_status", [
        ({"user_name": TESTER_NAME, "password": "contraseña_incorrecta"}, 401),
        ({"email": TESTER_EMAIL, "password": "contraseña_incorrecta"}, 401),
        ({"user_name": "NoExisteEsteUsuario", "password": PASSWORD}, 401),
        ({"email": "no.existe@gmail.com", "password": PASSWORD}, 401),
        ({"password": PASSWORD}, 422),                              # Ni user_name ni email
        ({"user_name": TESTER_NAME}, 422),                          # Sin contraseña
        ({"user_name": TESTER_NAME, "password": "corta"}, 422),     # Contraseña < 10
        ({"user_name": "ab", "password": PASSWORD}, 422),           # user_name < 3
        ({"email": "no-es-un-email", "password": PASSWORD}, 422),   # Email inválido
    ]
)
def test_login_errors(client: TestClient, credentials: dict, expected_status: int):
    response = client.post("/api/auth/login", json=credentials)

    logger.info(f"Test login error: {response.json()}")

    assert response.status_code == expected_status
    assert "access_token" not in response.json()


# Login (OAuth2 form, used by Swagger)
def test_token_endpoint(client: TestClient):
    response = client.post("/api/auth/token", data={"username": TESTER_NAME, "password": PASSWORD})

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


@pytest.mark.parametrize(
    "form", [
        {"username": TESTER_NAME, "password": "contraseña_incorrecta"},
        {"username": "NoExisteEsteUsuario", "password": PASSWORD},
    ]
)
def test_token_endpoint_errors(client: TestClient, form: dict):
    response = client.post("/api/auth/token", data=form)

    assert response.status_code == 401


@pytest.mark.parametrize(
    "form, missing_field", [
        ({"username": "", "password": PASSWORD}, "username"),
        ({"username": TESTER_NAME, "password": ""}, "password"),
        ({"username": "", "password": ""}, "username"),
        ({"password": PASSWORD}, "username"),        # Campo no enviado
        ({"username": TESTER_NAME}, "password"),
    ]
)
def test_token_endpoint_empty_fields(client: TestClient, form: dict, missing_field: str):
    # Un campo de formulario vacío cuenta como no enviado: da 422 (falta el campo)
    # y no llega al endpoint como "" (que daría 401).
    # FastAPI ya lo hacía con los parámetros Form sueltos, que es lo que usa
    # OAuth2PasswordRequestForm. La 0.149 lo extendió a los modelos de formulario.
    # Comprobado igual en FastAPI 0.141.1 y 0.168.4.
    response = client.post("/api/auth/token", data=form)

    assert response.status_code == 422
    missing = [err["loc"][-1] for err in response.json()["detail"] if err["type"] == "missing"]
    assert missing_field in missing


# Token usage
def test_login_token_gives_access(client: TestClient):
    login = client.post("/api/auth/login", json={"user_name": TESTER_NAME, "password": PASSWORD})
    token = login.json()["access_token"]

    response = client.get("/api/user/me", headers=bearer(token))

    assert response.status_code == 200
    assert response.json()["user_id"] == TESTER
    assert response.json()["user_name"] == TESTER_NAME


def test_no_token(client: TestClient):
    response = client.get("/api/user/me")

    assert response.status_code == 401


def test_expired_token(client: TestClient):
    # Margen amplio: create_access_token usa la hora local sin zona horaria
    token = create_access_token(TESTER_NAME, TESTER, timedelta(days=-1))

    response = client.get("/api/user/me", headers=bearer(token))

    assert response.status_code == 401


@pytest.mark.parametrize(
    "headers", [
        {"Authorization": "Token no valido"},                       # Esquema incorrecto
        {"Authorization": "Bearer"},                                # Sin token
        {"Authorization": "Bearer esto.no.es.un.jwt"},              # Token mal formado
        bearer(jwt.encode({"sub": TESTER_NAME, "id": TESTER}, "otra_clave_distinta_de_la_secret_key_real", algorithm=settings.ALGORITHM)),  # Firma incorrecta
        bearer(jwt.encode({"sub": TESTER_NAME}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)),  # Sin id
        bearer(jwt.encode({"id": TESTER}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)),        # Sin sub
    ]
)
def test_invalid_token(client: TestClient, headers: dict):
    response = client.get("/api/user/me", headers=headers)

    assert response.status_code == 401
