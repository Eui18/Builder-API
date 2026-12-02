from datetime import datetime, timezone

from app.exceptions import BuilderError, GenerationError, SiteNotFoundError
from app.models.site import Site, SiteStatus
from app.repositories.site_repository import SiteRepository
from app.schemas.site import SiteCreate
from app.services import html_generator


class SiteService:
    """Reglas de negocio: validar, registrar el sitio y generar sus archivos."""

    def __init__(self, repository: SiteRepository):
        self.repository = repository

    def create_site(self, data: SiteCreate) -> Site:
        template = html_generator.compile_template(data.template_html)
        site = self.repository.create(
            Site(
                name=data.name,
                description=data.description,
                status=SiteStatus.GENERATING.value,
                pages_count=len(data.pages),
                files=[],
            )
        )

        try:
            output_path, files = html_generator.generate_site(
                site_id=site.id,
                site_name=site.name,
                description=site.description,
                pages=[page.model_dump() for page in data.pages],
                template=template,
            )
        except BuilderError as exc:
            self._mark_as_failed(site, exc.message)
            raise type(exc)(f"{exc.message} (id del sitio: {site.id})") from exc
        except Exception as exc:
            self._mark_as_failed(site, str(exc))
            raise GenerationError(
                f"Error inesperado al generar el sitio (id del sitio: {site.id})"
            ) from exc

        site.status = SiteStatus.COMPLETED.value
        site.output_path = output_path
        site.files = files
        site.generated_at = datetime.now(timezone.utc)
        return self.repository.update(site)

    def get_site(self, site_id: str) -> Site:
        site = self.repository.get_by_id(site_id)
        if site is None:
            raise SiteNotFoundError(f"No existe un sitio con id '{site_id}'")
        return site

    def list_sites(self, skip: int, limit: int, status: SiteStatus | None) -> list[Site]:
        return self.repository.list(skip=skip, limit=limit, status=status)

    def _mark_as_failed(self, site: Site, message: str) -> None:
        site.status = SiteStatus.FAILED.value
        site.error_message = message[:1000]
        self.repository.update(site)