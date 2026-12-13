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
        ({"trip_id": 1, "paid_by": 1, "amount": 200, "name": "Test payment create 1"}, 201),
        ({"trip_id": 2, "paid_by": 2, "amount": 400, "name": "Test Payment create 2"}, 403), # Invalid paid_by 
        ({"trip_id": 1000, "paid_by": 1, "amount": 200, "name": "Test Payment create 3"}, 403), # Invalid trip_id
        ({"trip_id": 1, "paid_by": 1, "amount": -1, "name": "Test Payment create 5"}, 422), # Negative amount  
        ({"trip_id": 1, "paid_by": 1, "amount": 0, "name": "Test Payment create 6"}, 422), # amount = 0
    ]
)
def test_create_payment(auth_user: dict, client: TestClient, data, expected_status: int):
    response = client.post(f"/api/trip/{data['trip_id']}/payment", headers=auth_user, json=data)

    logger.info(f"respuesta del servidor a la peticion: {response.json()}")

    assert response.status_code == expected_status

@pytest.mark.parametrize(
    "data, trip_id, expected_status",[
        ({"payment_id": 1, "paid_by": 2}, 1, 200), 
        ({"payment_id": 1, "amount": 1000,}, 1, 200),
        ({"payment_id": 1, "name": "Test patch update name"}, 1, 200),
        ({"payment_id": 1, "description": "Test patch update description"}, 1, 200),
        ({"payment_id": 7, "description": None}, 1, 200)
    ]
)
def test_update_payment(
    auth_user: dict,
    client: TestClient, 
    data: dict, 
    trip_id: int, 
    expected_status: int
): 
    response = client.patch(f"/api/trip/{trip_id}/payment/{data['payment_id']}", headers=auth_user, json=data)

    logger.info(f"Test update, respuesta del servidor: {response.json()}")

    assert response.status_code == expected_status