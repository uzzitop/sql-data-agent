from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", hide_input_in_errors=True)

    postgres_user: str
    postgres_password: str
    postgres_db: str
    agente_lector_password: str
    anthropic_api_key: str

def connection_info(reader=False):
    settings = Settings()
    user = settings.postgres_user
    password = settings.postgres_password
    if reader:
        user = "agente_lector"
        password = settings.agente_lector_password
    return (
        f"host=127.0.0.1 port=5432 connect_timeout=5 "
        f"dbname={settings.postgres_db} "
        f"user={user} "
        f"password={password}"
    )