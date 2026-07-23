"""Settings from environment variables / .env."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # OpenAI — empty key => offline heuristic providers.
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    openai_embedding_model: str = "text-embedding-ada-002"

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/resumes"

    cors_origins: str = "http://localhost:5173,http://localhost:8080"

    local_embed_dim: int = 512
    max_upload_bytes: int = 5 * 1024 * 1024  # 5 MB

    @property
    def provider(self) -> str:
        return "openai" if self.openai_api_key.strip() else "heuristic"

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
