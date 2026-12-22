"""
Tests de /api/trip/{trip_id}/payment/{payment_id}/participants

Datos del seed que se usan (ver seed_data.py):
    viaje 1: miembros [1, 2]
    pagos 1-7: viaje 1, creados por Tester (1), participantes [1, 2]
    pago 8: viaje 2, creado por Tester2 (Tester no es miembro del viaje 2)
    pago 52: viaje 1, creado por Tester2
    usuario 3: no pertenece al viaje 1
"""
from fastapi.testclient import TestClient
import pytest
import logging


logger = logging.getLogger(__name__)


def participants_url(trip_id: int, payment_id: int, user_id: int | None = None) -> str:
    url = f"/api/trip/{trip_id}/payment/{payment_id}/participants"
    return url if user_id is None else f"{url}/{user_id}"


# Add participants
@pytest.mark.parametrize(
    "trip_id, payment_id, user_ids, expected_status", [
        (1, 1, [2], 409),       # Ya participa en el pago
        (1, 1, [1, 2], 409),    # Todos ya participan
        (1, 1, [3], 404),       # El usuario no está en el viaje
        (1, 1, [1, 1], 422),    # Participantes repetidos
        (1, 1, [], 422),        # Lista vacía
        (1, 52, [1], 403),      # Tester no es el creador del pago
        (1, 8, [1], 404),       # El pago es de otro viaje
        (1, 1000, [1], 404),    # El pago no existe
        (2, 8, [2], 404),       # Tester no es miembro del viaje
        (1000, 1, [1], 404),    # El viaje no existe
    ]
)
def test_add_participants(
    auth_user: dict,
    client: TestClient,
    trip_id: int,
    payment_id: int,
    user_ids: list[int],
    expected_status: int
):
    response = client.post(participants_url(trip_id, payment_id), headers=auth_user, json={"user_ids": user_ids})

    logger.info(f"Test add participants: {response.json()}")

    assert response.status_code == expected_status


def test_add_participants_without_token(client: TestClient):
    response = client.post(participants_url(1, 1), json={"user_ids": [2]})

    assert response.status_code == 401


def test_add_participants_invalid_body(auth_user: dict, client: TestClient):
    response = client.post(participants_url(1, 1), headers=auth_user, json={"user_id": 2})

    assert response.status_code == 422


# Remove participants
@pytest.mark.parametrize(
    "trip_id, payment_id, user_id, expected_status", [
        (1, 1, 2, 204),
        (1, 1, 1, 204),         # El creador puede quitarse a sí mismo
        (1, 1, 3, 404),         # No participa en el pago
        (1, 52, 1, 403),        # Tester no es el creador del pago
        (1, 8, 2, 404),         # El pago es de otro viaje
        (1, 1000, 1, 404),      # El pago no existe
        (2, 8, 2, 404),         # Tester no es miembro del viaje
        (1000, 1, 1, 404),      # El viaje no existe
    ]
)
def test_remove_participant(
    auth_user: dict,
    client: TestClient,
    trip_id: int,
    payment_id: int,
    user_id: int,
    expected_status: int
):
    response = client.delete(participants_url(trip_id, payment_id, user_id), headers=auth_user)

    logger.info(f"Test remove participant: {response.status_code} {response.text}")

    assert response.status_code == expected_status


def test_remove_all_participant(auth_user: dict, client: TestClient): 
    client.delete(participants_url(1,1,1), headers=auth_user)
    client.delete(participants_url(1,1,1), headers=auth_user)  # Se debe haber borrado el pago 
    res = client.get(f"/trip/{1}/payment/{1}") # Intenta obtener el pago 1 del viaje 1 

    logger.info(res.json())
    assert res.status_code == 404 


def test_remove_participant_without_token(client: TestClient):
    response = client.delete(participants_url(1, 1, 2))

    assert response.status_code == 401


# Full flow: every request shares the same transaction
def test_participants_flow(auth_user: dict, shared_client: TestClient):
    # Payment in trip 1 where only Tester participates
    create = shared_client.post(
        "/api/trip/1/payment",
        headers=auth_user,
        json={"paid_by": 1, "amount": 3000, "name": "Test payment split flow", "participants": [1]},
    )
    assert create.status_code == 201
    payment_id = create.json()["payment_id"]

    # Add Tester2
    add = shared_client.post(participants_url(1, payment_id), headers=auth_user, json={"user_ids": [2]})
    assert add.status_code == 201

    body = add.json()
    assert len(body) == 1
    assert body[0]["user_id"] == 2
    assert body[0]["payment_id"] == payment_id
    assert body[0]["created_at"] is not None

    # Adding them again is a conflict
    again = shared_client.post(participants_url(1, payment_id), headers=auth_user, json={"user_ids": [2]})
    assert again.status_code == 409

    # Remove Tester2: first time ok, second time they are no longer a participant
    remove = shared_client.delete(participants_url(1, payment_id, 2), headers=auth_user)
    assert remove.status_code == 204

    remove_again = shared_client.delete(participants_url(1, payment_id, 2), headers=auth_user)
    assert remove_again.status_code == 404

    # And can be added back
    re_add = shared_client.post(participants_url(1, payment_id), headers=auth_user, json={"user_ids": [2]})
    assert re_add.status_code == 201
