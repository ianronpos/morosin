from fastapi.testclient import TestClient
import pytest
import logging
from datetime import datetime
from fastapi import status
from schema.user_schema import CreateUserRequest, UserUpdate, UserLogin
from schema.trip_schema import TripCreate, TripUpdate 
from schema.token_schema import Token
from .utils import auth_user

logger = logging.getLogger(__name__)

@pytest.mark.parametrize(
        "create_trip, expected_status", [
            (TripCreate(trip_name="create_test_1", creator_id=1, start_date=datetime(2026, 7, 19), end_date=datetime(2026, 7, 22)), 201),            
            (TripCreate(trip_name="create_test_2", creator_id=8, start_date=datetime(2026, 7, 19), end_date=datetime(2026, 7, 22)), 401),
            ({'trip_name': 'create_test_1', 'creator_id': 1, 'currency': None, 'start_date': '2026-07-19T00:00:00', 'end_date': '2026-07-01T00:00:00'}, 422), 
            ({'trip_name': 'create_test_1', 'creator_id': 4, 'currency': None, 'start_date': '2026-07-19T00:00:00', 'end_date': '2026-07-01T00:00:00'}, 422)
        ]
)
def test_create_trip(auth_user: dict, client: TestClient, create_trip: TripCreate | dict[str, str | int | None], expected_status: int):

    data = create_trip.model_dump(mode="json") if isinstance(create_trip, TripCreate) else create_trip

    trip = client.post("/api/trip/", headers=auth_user, json=data)

    logger.info(str(trip.json()) + '\n')

    assert trip.status_code == expected_status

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
        ([1, 2, 3, 4], None, 200), 
        ([], UserLogin(user_name="Tester2", password="ianronco2006"), 404), 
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
    "trip_update, expected_status",[
        (TripUpdate(trip_id=1, trip_name="Japon2030"), 200),
        (TripUpdate(trip_id=1, currency="USD"), 200),
        (TripUpdate(trip_id=1, start_date=datetime(year=2026, month=6, day=15)), 200), 
        (TripUpdate(trip_id=1, end_date=datetime(year=2026, month=7, day=1)), 200),
        (TripUpdate(trip_id=1, trip_name="japon", currency="USD", start_date=datetime(year=2026, month=6, day=19), end_date=datetime(year=2026, month=6, day=22)), 200),
        (TripUpdate(trip_id=2, end_date=datetime(year=2026, month=5, day=1)), 422), 
        (TripUpdate(trip_id=3, start_date=datetime(year=2027, month=12, day=1)), 422),
        (TripUpdate(trip_id=4, start_date=datetime(year=2026, month=1, day=1)), 422),
        (TripUpdate(trip_id=4, end_date=datetime(year=2024, month=1, day=1)), 422),
        (TripUpdate(trip_id=5, trip_name="Forbidden"), 403),
        (TripUpdate(trip_id=80, trip_name="NotFund"), 404),
    ]
)
def test_patch_trip(auth_user: dict, client: TestClient, trip_update: TripUpdate, expected_status: int): 
    
    response = client.patch(f"/api/trip/update/{trip_update.trip_id}", headers=auth_user, json=trip_update.model_dump(mode="json", exclude_unset=True))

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