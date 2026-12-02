import html
import re
import shutil
from datetime import datetime, timezone

from jinja2 import Template, TemplateError, TemplateSyntaxError
from jinja2.sandbox import SandboxedEnvironment
from markupsafe import Markup

from app.config import settings
from app.exceptions import GenerationError, InvalidTemplateError

DEFAULT_TEMPLATE_FILE = settings.TEMPLATES_DIR / "default.html"

_env = SandboxedEnvironment(autoescape=True)


def load_default_template() -> str:
    try:
        return DEFAULT_TEMPLATE_FILE.read_text(encoding="utf-8")
    except OSError as exc:
        raise GenerationError(
            f"No se pudo leer la plantilla por defecto: {DEFAULT_TEMPLATE_FILE}"
        ) from exc


def compile_template(template_html: str | None) -> Template:
    """Compila la plantilla recibida (o la de por defecto) y valida su sintaxis."""
    source = (template_html or "").strip() or load_default_template()
    try:
        return _env.from_string(source)
    except TemplateSyntaxError as exc:
        raise InvalidTemplateError(
            f"La plantilla tiene un error de sintaxis (línea {exc.lineno}): {exc.message}"
        ) from exc


def text_to_html(text: str) -> Markup:
    """Convierte texto plano en párrafos HTML escapando cualquier etiqueta."""
    text = text.replace("\r\n", "\n")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    parts = []
    for paragraph in paragraphs:
        safe = html.escape(paragraph).replace("\n", "<br>\n")
        parts.append(f"<p>{safe}</p>")
    return Markup("\n".join(parts))


def generate_site(
    site_id: str,
    site_name: str,
    description: str | None,
    pages: list[dict],
    template: Template,
) -> tuple[str, list[str]]:
    """
    Genera un archivo HTML por página dentro de OUTPUT_DIR/<site_id>/.
    Devuelve (ruta de la carpeta, lista de archivos generados).
    """
    pages = sorted(pages, key=lambda page: page["slug"] != "index")

    site_dir = settings.OUTPUT_DIR / site_id
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    navigation = [
        {"title": page["title"], "slug": page["slug"], "filename": f"{page['slug']}.html"}
        for page in pages
    ]
    site_context = {"name": site_name, "description": description}

    try:
        site_dir.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        raise GenerationError(f"No se pudo crear la carpeta de salida: {exc}") from exc

    try:
        for page in pages:
            page_context = {
                "title": page["title"],
                "slug": page["slug"],
                "content_html": text_to_html(page["content"]),
            }
            rendered = template.render(
                site=site_context,
                page=page_context,
                pages=navigation,
                generated_at=generated_at,
            )
            (site_dir / f"{page['slug']}.html").write_text(rendered, encoding="utf-8")
    except TemplateError as exc:
        shutil.rmtree(site_dir, ignore_errors=True)
        raise InvalidTemplateError(f"Error al renderizar la plantilla: {exc}") from exc
    except OSError as exc:
        shutil.rmtree(site_dir, ignore_errors=True)
        raise GenerationError(f"No se pudieron escribir los archivos: {exc}") from exc

    files = [item["filename"] for item in navigation]
    return str(site_dir), files