from sqlalchemy import create_engine, text
import pytest
import logging
from fastapi.testclient import TestClient

from main import app
from database import Base, get_session
from config import DB_USER, DB_PASS, DB_HOST, TEST_DB_NAME
from .utils import test_engine, LocalSession
from .seed_data import seed_database, PASSWORD, TESTER_NAME

logger = logging.getLogger(__name__)

# Define override session and override dependency
def get_session_override():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = LocalSession(join_transaction_mode="create_savepoint", bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()

app.dependency_overrides[get_session] = get_session_override


# Crea la BD de test desde cero al empezar y la borra al terminar
@pytest.fixture(autouse=True, scope='session')
def setUp_database():
    server_engine = create_engine(f"mariadb+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}", isolation_level="AUTOCOMMIT")

    with server_engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE IF EXISTS `{TEST_DB_NAME}`"))
        conn.execute(text(f"CREATE DATABASE `{TEST_DB_NAME}` CHARACTER SET utf8mb4"))

    try:
        Base.metadata.create_all(bind=test_engine)
        with LocalSession() as session:
            seed_database(session)
            session.commit()
        logger.info("Database successfully created, and seed data loaded")
        yield
    finally:
        test_engine.dispose()
        with server_engine.connect() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{TEST_DB_NAME}`"))
        server_engine.dispose()


#Get client 
@pytest.fixture
def client(): 
    return TestClient(app)


@pytest.fixture
def shared_client():
    """
    Cliente en el que todas las peticiones del test comparten una misma transacción.

    Con `client` cada petición hace rollback al terminar, así que no se puede
    encadenar (crear algo y luego usarlo). Aquí el rollback se hace al final del test.
    """
    connection = test_engine.connect()
    transaction = connection.begin()
    session = LocalSession(join_transaction_mode="create_savepoint", bind=connection)

    def get_shared_session():
        yield session

    app.dependency_overrides[get_session] = get_shared_session
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides[get_session] = get_session_override
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def auth_user(client) -> dict:
    response = client.post("/api/auth/login", json={"user_name": TESTER_NAME, "password": PASSWORD})

    assert response.status_code == 200

    return {"Authorization": f"{response.json()["token_type"]} {response.json()["access_token"]}"}
