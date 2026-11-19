from sqlalchemy import create_engine, text 
import pytest
import logging 
from fastapi.testclient import TestClient

from main import app
from database import Base, get_session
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

from .seed_data import seed_user, seed_trips, seed_trip_member, seed_payment
app.dependency_overrides[get_session] = get_session_override

def database_is_empty(server_engine, name: str = "morosin_test") -> bool:
    """True si la base de datos no tiene tablas (ni vistas)."""
    with server_engine.connect() as conn:
        count = conn.execute(
            text("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = :n"),
            {"n": name},
        ).scalar()

    return count == 0

#Create db and delete at end
@pytest.fixture(autouse=True, scope='session')
def setUp_database(): 
    server_engine = create_engine(f"mariadb+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}", isolation_level="AUTOCOMMIT")

    if database_is_empty(server_engine):
        try: 
            session = LocalSession()
    
            Base.metadata.create_all(bind=test_engine)
            users = seed_user(session)
            trip_and_creators = seed_trips(session, users)
            trip_members = seed_trip_member(session, users, trip_and_creators[0], trip_and_creators[1])
            payments = seed_payment(session, trip_members) 
            logger.info("Database successfully create, and seed data loaded")
            session.commit()
            session.close()
            yield 
        finally:
            pass
    else: 
        #Base.metadata.drop_all(bind=test_engine)
        yield


#Get client 
@pytest.fixture
def client(): 
    return TestClient(app)
