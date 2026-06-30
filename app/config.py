from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./documents.db"
    elastic_url: str = "http://localhost:9200"
    elastic_index: str = "documents"
    search_size: int = 20

    # On startup, if the DB is empty, automatically load this CSV file.
    auto_load: bool = True
    csv_path: str = "posts.csv"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()