import pytest
import logging
from schema.user_schema import CreateUserRequest
from .seed_data import PASSWORD, TESTER, TESTER2, TESTER_NAME

logger = logging.getLogger(__name__)


@pytest.mark.parametrize(
        "user, expected_response", [
            (CreateUserRequest(user_name="Ian", email="ian.ronco2006@gmail.com", password="ianronco2006"), 201),
            (CreateUserRequest(user_name="Tester", email="ianuser@gmail.com", password="ianronco2006"), 409),
            (CreateUserRequest(user_name="IandupeEmail", email="tester@gmail.com", password="ianronco2006"), 409), 
        ]
)
def test_create(client, user: CreateUserRequest, expected_response: int): 
    reponse = client.post("/api/user/", json=user.model_dump())

    logger.info(reponse.json())
    assert reponse.status_code == expected_response

UPDATE_URL = "/api/user/me"


@pytest.mark.parametrize("update_payload, expected_status", [
    ({"current_password": PASSWORD, "user_name": "TesterUpdate"}, 200),
    ({"current_password": PASSWORD, "user_name": "Tester2"}, 409),            # user_name ya en uso
    ({"current_password": PASSWORD, "email": "Tester2@gmail.com"}, 409),      # email ya en uso
    ({"current_password": "contraseña_mala", "user_name": "Hacker"}, 403),    # contraseña actual incorrecta
    ({"current_password": "contraseña_mala", "email": "hacker@gmail.com"}, 403),
    ({"user_name": "SinPassword"}, 422),                                      # falta current_password
    ({"current_password": PASSWORD}, 422),                                    # nada que cambiar
    ({"current_password": PASSWORD, "password": "corta"}, 422),               # nueva contraseña < 10
])
def test_update(auth_user, client, update_payload: dict, expected_status: int):
    response = client.patch(UPDATE_URL, json=update_payload, headers=auth_user)

    logger.info(response.json())
    assert response.status_code == expected_status


def test_update_without_token(client):
    response = client.patch(UPDATE_URL, json={"current_password": PASSWORD, "user_name": "SinToken"})

    assert response.status_code == 401


def test_update_ignores_user_id_in_body(auth_user, client):
    # El usuario a modificar sale del token: un user_id en el body no cambia a otro usuario
    response = client.patch(UPDATE_URL, headers=auth_user,
                            json={"current_password": PASSWORD, "user_id": TESTER2, "user_name": "NoSoyTester2"})

    assert response.status_code == 200
    assert response.json()["user_id"] == TESTER


def test_update_password(auth_user, shared_client):
    new_password = "nueva_contraseña_123"

    response = shared_client.patch(UPDATE_URL, headers=auth_user,
                                   json={"current_password": PASSWORD, "password": new_password})
    assert response.status_code == 200

    # La nueva entra y la antigua ya no
    new_login = shared_client.post("/api/auth/login", json={"user_name": TESTER_NAME, "password": new_password})
    old_login = shared_client.post("/api/auth/login", json={"user_name": TESTER_NAME, "password": PASSWORD})
    assert new_login.status_code == 200
    assert old_login.status_code == 401
