from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import DB_USER, DB_PASS, DB_HOST, DB_NAME

class Base(DeclarativeBase): 
    pass 


engine = create_engine(f"mariadb+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}?charset=utf8mb4", echo=True)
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