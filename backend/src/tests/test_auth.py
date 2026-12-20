import logging
from schema.user_schema import CreateUserRequest, UserLogin
import pytest


logger = logging.getLogger(__name__)

# TODO: Create login error test

def test_login(client): 

    #Create new user
    create_user = CreateUserRequest(user_name="IanLogin", email="ian.login@gmail.com", password="ianronco2006")
    create_response = client.post("/api/user", json=create_user.model_dump())

    # Get response values
    user_data = create_response.json()
    user = UserLogin(user_name="IanLogin", password="ianronco2006")

    logger.info(f"Payload enviado {user.model_dump()}")

    response = client.post(f"/api/auth/login", json=user.model_dump())

    assert response.status_code == 200
    logger.info(f"User token = {response.json()["access_token"]}")



# Token test
def test_invalid_token(client): 
    response = client.get(f"/api/user/me", headers={"Authorization": "Token no valido"})

    assert response.status_code == 401

def test_no_token(client): 
    response = client.get(f"/api/user/me")

    assert response.status_code == 401

