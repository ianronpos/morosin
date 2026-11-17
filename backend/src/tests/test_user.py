import pytest
import logging
from schema.user_schema import CreateUserRequest, UserUpdate, UserLogin
from .utils import auth_user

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

@pytest.mark.parametrize("update_payload, expected_status",[
    (UserUpdate(user_name="TesterUpdate"), 200),
    (UserUpdate(user_name="Tester2"), 409), 
    (UserUpdate(email="Tester2@gmail.com"), 409)
])
def test_invalid_update(auth_user, client, update_payload: UserUpdate, expected_status: int): 
    # Try update user 
    user_update = update_payload.model_dump()

    update_response = client.patch("/api/user/", 
                                   json=user_update,
                                   headers=auth_user
                                   )

    logger.info(update_response.json())
    assert update_response.status_code == expected_status
