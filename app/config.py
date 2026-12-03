import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def _resolve_dir(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else BASE_DIR / path


class Settings:
    APP_NAME: str = "CMS Builder API"
    APP_VERSION: str = "2.0.0"

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/builder_db",
    )
    OUTPUT_DIR: Path = _resolve_dir(os.getenv("OUTPUT_DIR", "output"))
    TEMPLATES_DIR: Path = BASE_DIR / "templates"
    API_KEY: str = os.getenv("API_KEY", "").strip()

    METRICS_INGEST_URL: str = os.getenv("METRICS_INGEST_URL", "").strip()

    # Publicación real en GitHub (ej. Eui18/landing-Vio)
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "").strip()
    GITHUB_REPO: str = os.getenv("GITHUB_REPO", "Eui18/landing-Vio").strip()
    GITHUB_BRANCH: str = os.getenv("GITHUB_BRANCH", "main").strip() or "main"


settings = Settings()