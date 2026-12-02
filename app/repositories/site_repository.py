from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.site import Site, SiteStatus


class SiteRepository:
    """Único lugar donde se habla con la base de datos."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, site: Site) -> Site:
        self.db.add(site)
        self.db.commit()
        self.db.refresh(site)
        return site

    def get_by_id(self, site_id: str) -> Site | None:
        return self.db.get(Site, site_id)

    def list(self, skip: int, limit: int, status: SiteStatus | None = None) -> list[Site]:
        query = select(Site).order_by(Site.created_at.desc())
        if status is not None:
            query = query.where(Site.status == status.value)
        query = query.offset(skip).limit(limit)
        return list(self.db.scalars(query).all())

    def update(self, site: Site) -> Site:
        self.db.commit()
        self.db.refresh(site)
        return site