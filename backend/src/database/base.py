from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import settings

class Base(DeclarativeBase): 
    pass 


engine = create_engine(f"mariadb+pymysql://{settings.DB_USER}:{settings.DB_PASS}@{settings.DB_HOST}/{settings.DB_NAME}?charset=utf8mb4", echo=True)
LocalSession = sessionmaker(autoflush=False, bind=engine)

def get_session(): 
    try: 
        session = LocalSession()
        yield session
    except Exception: 
        session.rollback()
        raise
    finally: 
        session.close()