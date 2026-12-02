import secrets

from fastapi import Depends, Security
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.exceptions import UnauthorizedError
from app.repositories.site_repository import SiteRepository
from app.services.site_service import SiteService

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str | None = Security(api_key_header)) -> None:
    """Rechaza la petición si falta el header X-API-Key o no coincide."""
    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"), settings.API_KEY.encode("utf-8")
    ):
        raise UnauthorizedError("API key inválida o ausente (header X-API-Key)")


def get_site_service(db: Session = Depends(get_db)) -> SiteService:
    return SiteService(SiteRepository(db))