from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pytest
from config import DB_USER, DB_PASS, DB_HOST
from schema.user_schema import UserLogin


test_engine = create_engine(f"mariadb+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/morosin_test?charset=utf8mb4", 
                            echo=False)
LocalSession = sessionmaker(bind=test_engine, autoflush=False)

@pytest.fixture()
def auth_user(client) -> dict: 
    user_update = UserLogin(user_name="Tester", password="peepoclown    ")

    response = client.post("/api/auth/login", json=user_update.model_dump())

    assert response.status_code == 200

    return {"Authorization": f"{response.json()["token_type"]} {response.json()["access_token"]}"}
