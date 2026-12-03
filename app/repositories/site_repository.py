from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.site import SiteBuild


class SiteRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, build: SiteBuild) -> SiteBuild:
        self.db.add(build)
        self.db.commit()
        self.db.refresh(build)
        return build

    def list_recent(self, limit: int = 20) -> list[SiteBuild]:
        stmt = select(SiteBuild).order_by(SiteBuild.created_at.desc()).limit(limit)
        return list(self.db.scalars(stmt).all())
