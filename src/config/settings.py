from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_temperature: float = 0.0

    embedding_model: str = "BAAI/bge-small-en-v1.5"
    chroma_persist_dir: str = "./data/chroma_db"
    chroma_collection: str = "knowledge_base"

    log_level: str = "INFO"

    api_keys: str = "demo-key-001,prod-key-001"
    rate_limit_max_requests: int = 30
    rate_limit_window_seconds: int = 60

    model_config = {"env_file": ".env", "extra": "ignore"}

    def get_api_keys_map(self) -> dict[str, dict]:
        keys = {}
        for i, key in enumerate(self.api_keys.split(",")):
            key = key.strip()
            if key:
                tier = "pro" if "prod" in key else "free"
                keys[key] = {"name": f"user_{i}", "tier": tier}
        return keys


@lru_cache
def get_settings() -> Settings:
    return Settings()
