from fastapi.testclient import TestClient
import pytest 
import logging

from schema.user_schema import UserLogin
from .utils import auth_user
from schema.payment_schema import PaymentCreate

logger = logging.getLogger(__name__)

#Revisar los status_code devueltos y modificar los valores esperados s

@pytest.mark.parametrize(
    "data, expected_status",  [
        ({"trip_id": 1, "paid_by": 1, "amount": 200, "name": "Test payment create 1", "participants": [1]}, 201),
        ({"trip_id": 1, "paid_by": 200, "amount": 400, "name": "Test Payment create 2", "participants": [1]}, 404), # Invalid paid_by 
        ({"trip_id": 1000, "paid_by": 1, "amount": 200, "name": "Test Payment create 3", "participants": [1]}, 404), # Invalid trip_id
        ({"trip_id": 1, "paid_by": 1, "amount": -1, "name": "Test Payment create 5", "participants": [1]}, 422), # Negative amount  
        ({"trip_id": 1, "paid_by": 1, "amount": 0, "name": "Test Payment create 6", "participants": [1]}, 422), # amount = 0
    ]
)
def test_create_payment(auth_user: dict, client: TestClient, data, expected_status: int):
    response = client.post(f"/api/trip/{data['trip_id']}/payment", headers=auth_user, json=data)

    logger.info(f"respuesta del servidor a la peticion: {response.json()}")

    assert response.status_code == expected_status

@pytest.mark.parametrize(
    "data, payment_id, trip_id, expected_status",[
        ({"paid_by": 2}, 1, 1, 200), 
        ({"amount": 1000,}, 1, 1, 200),
        ({"name": "Test patch update name"}, 1, 1, 200),
        ({"description": "Test patch update description"}, 1, 1, 200),
        ({"description": None}, 7, 1, 200),
        ({"paid_by": 20}, 8, 2, 404), # Diffrent creator
        ({"paid_by": 3}, 1, 1, 404), # Paid_by not in trip #TODO: revisar error
        ({"name": None}, 1, 1, 422), #  name == None
        ({"paid_by": None}, 1, 1, 404), #paid_by == None
        ({"amount": None}, 1, 1, 422), # amount == None
        ({}, 100, 1, 404), # Payment not found 
        ({}, 1, 200, 404),# Trip not found
    ]
)
def test_update_payment(
    auth_user: dict,
    client: TestClient, 
    data: dict, 
    payment_id: int, 
    trip_id: int, 
    expected_status: int
): 
    response = client.patch(f"/api/trip/{trip_id}/payment/{payment_id}", headers=auth_user, json=data)

    logger.info(f"Test update, respuesta del servidor: {response.json()}")

    assert response.status_code == expected_status

@pytest.mark.parametrize(
    "trip_id, payment_id, expected_status", [
        (1,1,200),
        (1,2,200), 
        (100,2,404),
        (1,100,404),
        (2,2, 404),
    ]
)
def test_get_payment(
    auth_user: dict, 
    client: TestClient, 
    trip_id: int, 
    payment_id: int,
    expected_status: int
): 
    response = client.get(f"/api/trip/{trip_id}/payment/{payment_id}", headers=auth_user)

    logger.info(f"Test get single payment: {response.json()}")

    assert response.status_code == expected_status


@pytest.mark.parametrize(
    "trip_id, expected_status", [
        (1,200),
        (2,404), 
        (100, 404), 
    ]
)
def test_get_payments(
    auth_user: dict, 
    client: TestClient, 
    trip_id: int,
    expected_status: int
):
    response = client.get(f"/api/trip/{trip_id}/payments", headers=auth_user)

    logger.info(f"Test get clients payment {response.json()}")

    assert response.status_code == expected_status

@pytest.mark.parametrize(
    "trip_id, payment_id,  expected_status", [
        (1,1,200),
        (2,8,404), # Not in trip 
        (1, 52, 403) # Not the creator
    ]
)
def test_delete_payment(
    auth_user: dict, 
    client: TestClient, 
    trip_id: int, 
    payment_id: int,
    expected_status: int
): 
    response = client.delete(f"/api/trip/{trip_id}/payment/{payment_id}", headers=auth_user)

    logger.info(f"Test delete payment {response.json()}")

    assert response.status_code == expected_status