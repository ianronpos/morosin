from fastapi.testclient import TestClient
import pytest
import logging
from datetime import date
from schema.user_schema import UserLogin
from schema.trip_schema import TripCreate, TripUpdate 
from .seed_data import TESTER, TESTER2

logger = logging.getLogger(__name__)

@pytest.mark.parametrize(
        "create_trip, expected_status", [
            (TripCreate(trip_name="create_test_1", start_date=date(2026, 7, 19), end_date=date(2026, 7, 22)), 201),
            ({'trip_name': 'create_test_1', 'currency': None, 'start_date': '2026-07-19', 'end_date': '2026-07-01'}, 422),  # Fin antes del inicio
            ({'trip_name': 'create_test_1', 'start_date': '2026-07-19', 'end_date': '2026-07-19'}, 422),                     # Mismo día
        ]
)
def test_create_trip(auth_user: dict, client: TestClient, create_trip: TripCreate | dict[str, str | int | None], expected_status: int):

    data = create_trip.model_dump(mode="json") if isinstance(create_trip, TripCreate) else create_trip

    trip = client.post("/api/trip/", headers=auth_user, json=data)

    logger.info(str(trip.json()) + '\n')

    assert trip.status_code == expected_status
    if expected_status == 201:
        assert trip.json()["creator_id"] == TESTER


def test_create_trip_ignores_creator_in_body(auth_user: dict, client: TestClient):
    # El creador sale del token: un creator_id en el body se ignora
    trip = client.post("/api/trip/", headers=auth_user, json={"trip_name": "ajeno", "creator_id": TESTER2})

    assert trip.status_code == 201
    assert trip.json()["creator_id"] == TESTER

@pytest.mark.parametrize(
    "trip_id, expected_status", [
        (1, 200), 
        (200, 404),
        (8, 401)
    ]
)
def test_get_trip(auth_user: dict, client: TestClient, trip_id: int, expected_status: int): 

    # Try get trip
    trip = client.get(f"/api/trip/{trip_id}", headers=auth_user)

    logger.info(str(trip.json()) + '\n')

    assert trip.status_code == expected_status

@pytest.mark.parametrize(
    "expected_ids, other_user, expected_status", [ 
        ([1, 3, 4], None, 200), 
        ([1, 2], UserLogin(user_name="Tester2", password="peepoclown"), 200),
    ]
)

def test_get_trips(auth_user: dict, client: TestClient, expected_ids: list[int], other_user: None | UserLogin, expected_status: int): 
    
    if other_user is not None: 
        user_login = other_user
        response = client.post("/api/auth/login", json=user_login.model_dump())

        assert response.status_code == 200

        auth_user =  {"Authorization": f"{response.json()["token_type"]} {response.json()["access_token"]}"}
    
    response = client.get("api/trip/me/all", headers=auth_user)

    
    assert response.status_code == expected_status

    if response.status_code != 404: 
        logger.info(f"ids devueltos: {[trip["trip_id"] for trip in response.json()]}\n")
    
        trip_ids = [trip["trip_id"] for trip in response.json()]    
        assert set(trip_ids) == set(expected_ids)


@pytest.mark.parametrize(
    "trip_id, trip_update, expected_status",[
        (1, TripUpdate(trip_name="Japon2030"), 200),
        (1, TripUpdate(currency="USD"), 200),
        (1, TripUpdate(start_date=date(2026, 6, 15)), 200), 
        (1, TripUpdate(end_date=date(2026, 7, 1)), 200),
        (1, TripUpdate(trip_name="japon", currency="USD", start_date=date(2026, 6, 19), end_date=date(2026, 6, 22)), 200),
        (2, TripUpdate(end_date=date(2026, 5, 1)), 403), 
        (3, TripUpdate(start_date=date(2027, 12, 1)), 422),
        (4, TripUpdate(start_date=date(2026, 1, 1)), 422),
        (4, TripUpdate(end_date=date(2024, 1, 1)), 422),
        (5, TripUpdate(trip_name="Forbidden"), 403),
        (80, TripUpdate(trip_name="NotFund"), 404),
    ]
)
def test_patch_trip(auth_user: dict, client: TestClient, trip_id: int, trip_update: TripUpdate, expected_status: int): 
    
    response = client.patch(f"/api/trip/update/{trip_id}", headers=auth_user, json=trip_update.model_dump(mode="json", exclude_unset=True))

    assert response.status_code == expected_status


@pytest.mark.parametrize(
    "trip_id, expected_status",[
        (1, 200),
        (20, 404), # Trip doesnt exist
        (7, 403) # Forbidden 
    ]
)

def test_delete_trip(auth_user: dict, client: TestClient, trip_id: int, expected_status: int): 
    response = client.delete(f"/api/trip/delete/{trip_id}", headers=auth_user)

    logger.info(f"Respuesta del borrado: {response.json()}")
    logger.info(f"Codigo de respuesta: {response.status_code}")

    assert response.status_code == expected_status