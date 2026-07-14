from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    minio_endpoint: str = "localhost:9000"
    minio_root_user: str = "minioadmin"
    minio_root_password: str = "minioadmin123"
    minio_bucket: str = "documents"
    minio_secure: bool = False

    # Google Gemini API Key
    google_api_key: str

    # Allowed document categories
    allowed_categories: list[str] = [
        "hr",
        "compliance",
        "technical",
        "project",
        "finance",
    ]

    class Config:
        env_file = ".env"


settings = Settings()