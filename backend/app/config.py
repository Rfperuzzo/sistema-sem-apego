"""Configuração da aplicação, lida de variáveis de ambiente / backend/.env.

Nenhum segredo tem valor padrão utilizável: JWT_SECRET é obrigatório e precisa
ter pelo menos 32 caracteres. Copie backend/.env.example para backend/.env e
preencha os valores locais antes de subir a API.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # PostgreSQL local de desenvolvimento (ver database/setup.sql e docker-compose.yml).
    database_url: str = "postgresql+psycopg://banda:troque-esta-senha-local@localhost:5432/ritmo_da_banda"
    jwt_secret: str = Field(min_length=32)
    access_token_minutes: int = 720
    web_origins: str = "http://localhost:5500,http://127.0.0.1:5500"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.web_origins.split(",") if origin.strip()]


settings = Settings()
