from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
import pytest
import logging
from fastapi.testclient import TestClient

from main import app
from database import get_session
from config import settings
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


ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def run_migrations():
    """Crea las tablas con las migraciones de Alembic, igual que en producción."""
    alembic_cfg = Config(str(ALEMBIC_INI))
    alembic_cfg.attributes["configure_logger"] = False
    alembic_cfg.set_main_option("sqlalchemy.url", test_engine.url.render_as_string(hide_password=False).replace("%", "%%"))
    command.upgrade(alembic_cfg, "head")


# Crea la BD de test desde cero al empezar y la borra al terminar (salvo KEEP_TEST_DB)
@pytest.fixture(autouse=True, scope='session')
def setUp_database():
    server_engine = create_engine(f"mariadb+pymysql://{settings.DB_USER}:{settings.DB_PASS}@{settings.DB_HOST}", isolation_level="AUTOCOMMIT")

    with server_engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE IF EXISTS `{settings.TEST_DB_NAME}`"))
        conn.execute(text(f"CREATE DATABASE `{settings.TEST_DB_NAME}` CHARACTER SET utf8mb4"))

    try:
        run_migrations()
        with LocalSession() as session:
            seed_database(session)
            session.commit()
        logger.info("Database successfully created, and seed data loaded")
        yield
    finally:
        test_engine.dispose()
        # KEEP_TEST_DB=1 uv run pytest -> no la borra, para poder revisarla.
        # La siguiente ejecución la borra y la vuelve a crear igualmente.
        if settings.KEEP_TEST_DB:
            logger.info("KEEP_TEST_DB activo: la BD %s no se borra", settings.TEST_DB_NAME)
        else:
            with server_engine.connect() as conn:
                conn.execute(text(f"DROP DATABASE IF EXISTS `{settings.TEST_DB_NAME}`"))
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
