from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# .env de la carpeta backend/, se ejecute desde donde se ejecute
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    # Obligatorias: si falta alguna, la app no arranca y dice cuál
    DB_USER: str
    DB_PASS: str
    DB_HOST: str
    DB_NAME: str
    SECRET_KEY: str

    # Con valor por defecto
    ALGORITHM: str = "HS256"
    TEST_DB_NAME: str = "morosin_test"
    KEEP_TEST_DB: bool = False


settings = Settings()
