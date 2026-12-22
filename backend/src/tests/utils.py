from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import DB_USER, DB_PASS, DB_HOST, TEST_DB_NAME


test_engine = create_engine(f"mariadb+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{TEST_DB_NAME}?charset=utf8mb4", 
                            echo=False)
LocalSession = sessionmaker(bind=test_engine, autoflush=False)
