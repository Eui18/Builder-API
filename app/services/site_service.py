from app.exceptions import BuilderError
from app.models.site import SiteBuild
from app.repositories.site_repository import SiteRepository
from app.services import deploy_service, html_generator


class SiteService:
    """Compila vistas previas y publica cambios reales para landing y blog."""

    def __init__(self, repository: SiteRepository):
        self.repository = repository

    def preview_landing(self, sections: list[dict]) -> str:
        return html_generator.render_landing_html(sections, inline_css=True)

    def preview_blog(self, posts: list[dict]) -> str:
        return html_generator.render_blog_html(posts, inline_css=True)

    def publish_landing(self, sections: list[dict]) -> dict:
        html_content = html_generator.render_landing_html(sections, inline_css=False)
        html_generator.write_local_artifact("index.html", html_content)
        return self._publish_to_github(
            project="landing",
            target_file="index.html",
            html_content=html_content,
            commit_message="CMS: actualizar contenido de landing (index.html)",
        )

    def publish_blog(self, posts: list[dict]) -> dict:
        html_content = html_generator.render_blog_html(posts, inline_css=False)
        html_generator.write_local_artifact("landing/blog.html", html_content)
        return self._publish_to_github(
            project="blog",
            target_file="landing/blog.html",
            html_content=html_content,
            commit_message="CMS: actualizar publicaciones del blog (landing/blog.html)",
        )

    def list_history(self, limit: int = 20) -> list[SiteBuild]:
        return self.repository.list_recent(limit=limit)

    def _publish_to_github(
        self,
        project: str,
        target_file: str,
        html_content: str,
        commit_message: str,
    ) -> dict:
        try:
            deployed_url, message = deploy_service.commit_file_to_github(
                target_file, html_content, commit_message
            )
            self.repository.create(
                SiteBuild(
                    project=project,
                    target_file=target_file,
                    status="published",
                    deployed_url=deployed_url,
                )
            )
            return {
                "project": project,
                "target_file": target_file,
                "status": "published",
                "deployed_url": deployed_url,
                "message": message,
            }
        except BuilderError as exc:
            self.repository.create(
                SiteBuild(
                    project=project,
                    target_file=target_file,
                    status="failed",
                    error_message=exc.message,
                )
            )
            raise
