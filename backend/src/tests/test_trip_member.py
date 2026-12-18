
from fastapi.testclient import TestClient
from fastapi import status
import pytest 
import logging
from schema.user_schema import UserLogin
from schema.trip_member_schema import TripMemberCreate
from .utils import auth_user

logger = logging.getLogger(__name__)

# Mirar si el exception usernotintrip va como 403 o 404 

@pytest.mark.parametrize(
    "trip_member, expected_status", [
        (TripMemberCreate(trip_id=6), 201), 
        (TripMemberCreate(trip_id=1), 409), # Integrity Error
        (TripMemberCreate(trip_id=15) ,404)
    ]
)
def test_create_tripmember(auth_user: dict, client: TestClient, trip_member: TripMemberCreate, expected_status: int): 
    create = client.post("/api/trip-member/", headers=auth_user, json=trip_member.model_dump())

    logger.info(create.json())
    assert create.status_code == expected_status

@pytest.mark.parametrize(
    "user_id, trip_id, expected_status", [ 
        (1,1,200), 
        (1,5,404), 
        (1000,1,401),
        (1,500,404)
    ]
)
def test_get_tripmember(auth_user:dict,  client: TestClient, user_id: int, trip_id: int, expected_status: int): 
    get = client.get(f"/api/trip-member/{trip_id}/members/{user_id}", headers=auth_user)

    assert get.status_code == expected_status

@pytest.mark.parametrize(
    "trip_id, expected_status", [ 
        (1,200),
        (2,404), 
        (100,404)
    ]
)
def test_get_all_trip_member(auth_user: dict, client: TestClient, trip_id: int, expected_status: int): 
    logger.info("\n")
    get = client.get(f"/api/trip-member/{trip_id}/members", headers=auth_user)
    logger.info(get.json())
    assert get.status_code == expected_status

@pytest.mark.parametrize(
    "trip_id, expected_status", [
        (1,200), 
        (6,404), 
        (1000, 404)
    ]
)
def test_delete_tripmember(auth_user: dict, client: TestClient, trip_id: int, expected_status: int): 
    delete = client.delete(f"/api/trip-member/delete/{trip_id}", headers=auth_user)

    logger.info(delete.status_code)

    assert delete.status_code == expected_status
