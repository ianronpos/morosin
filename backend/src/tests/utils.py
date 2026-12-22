from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import settings

test_engine = create_engine(f"mariadb+pymysql://{settings.DB_USER}:{settings.DB_PASS}@{settings.DB_HOST}/{settings.TEST_DB_NAME}?charset=utf8mb4", 
                            echo=False)
LocalSession = sessionmaker(bind=test_engine, autoflush=False)
