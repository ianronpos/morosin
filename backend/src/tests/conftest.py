from sqlalchemy import create_engine, text 
import pytest
import logging 
from fastapi.testclient import TestClient
from database import Base, get_session
from main import app
from config import DB_USER, DB_PASS, DB_HOST
from .utils import test_engine, LocalSession

logger = logging.getLogger(__name__)

# Define override session and override dependency 
def get_session_override(): 
    try: 
        connection = test_engine.connect()
        transaction = connection.begin()
        session = LocalSession(join_transaction_mode="create_savepoint", bind=connection)
        yield session 
    finally: 
        session.close()
        transaction.rollback()
        connection.close()

from .seed_data import seed_user, seed_trips, seed_trip_member
app.dependency_overrides[get_session] = get_session_override

def database_is_empty(server_engine, name: str = "morosin_test") -> bool:
    """True si la base de datos no tiene tablas (ni vistas)."""
    with server_engine.connect() as conn:
        count = conn.execute(
            text("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = :n"),
            {"n": name},
        ).scalar()

    logger.info(f"Valor devuelto {count==0}")
    return count == 0

#Create db and delete at end
@pytest.fixture(autouse=True, scope='session')
def setUp_database(): 
    server_engine = create_engine(f"mariadb+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}", isolation_level="AUTOCOMMIT")

    if database_is_empty(server_engine): 
        Base.metadata.create_all(bind=test_engine)
        logger.info(f"tablas de la base de datos creadas")
        users = seed_user()
        trips = seed_trips(users)
        trip_members = seed_trip_member(users, trips)
        logging.info("Database successfully create, and seed data loaded")
        yield 
#    Base.metadata.drop_all(bind=test_engine)
    else: 
        yield


#Get client 
@pytest.fixture
def client(): 
    return TestClient(app)
