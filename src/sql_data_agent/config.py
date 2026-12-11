from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", hide_input_in_errors=True)

    postgres_user: str
    postgres_password: str
    postgres_db: str


def connection_info():
    settings = Settings()
    return (
        f"host=127.0.0.1 port=5432 connect_timeout=5 "
        f"dbname={settings.postgres_db} "
        f"user={settings.postgres_user} "
        f"password={settings.postgres_password}"
    )