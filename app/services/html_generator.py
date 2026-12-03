import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import settings
from app.exceptions import GenerationError

_env = Environment(
    loader=FileSystemLoader(str(settings.TEMPLATES_DIR)),
    autoescape=select_autoescape(["html"]),
)


def _read_inline_css() -> str:
    css_file = settings.TEMPLATES_DIR / "landing_vio.css"
    try:
        return css_file.read_text(encoding="utf-8")
    except OSError:
        return ""


def _build_metrics_snippet(project_id: str, page_path: str) -> str:
    if not settings.METRICS_INGEST_URL:
        return ""
    payload = json.dumps(
        {
            "site_id": project_id,
            "page_path": page_path,
            "event_type": "page_view",
        }
    )
    endpoint = json.dumps(settings.METRICS_INGEST_URL)
    return (
        "<script>(function(){"
        f"var url={endpoint},body={payload};"
        "try{if(navigator.sendBeacon){"
        "navigator.sendBeacon(url,new Blob([body],{type:'application/json'}));return;}"
        "fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:body,keepalive:true});"
        "}catch(e){}"
        "})();</script>"
    )


def render_landing_html(sections: list[dict], inline_css: bool = False) -> str:
    try:
        template = _env.get_template("landing_vio.html")
        ordered = sorted(sections, key=lambda s: s.get("order_index", 0))
        return template.render(
            sections=ordered,
            inline_css=_read_inline_css() if inline_css else "",
            tracking_snippet="" if inline_css else _build_metrics_snippet("landing", "/"),
        )
    except Exception as exc:
        raise GenerationError(f"No se pudo renderizar la landing: {exc}") from exc


def render_blog_html(posts: list[dict], inline_css: bool = False) -> str:
    try:
        template = _env.get_template("blog_vio.html")
        return template.render(
            posts=posts,
            inline_css=_read_inline_css() if inline_css else "",
            tracking_snippet="" if inline_css else _build_metrics_snippet("blog", "/blog"),
        )
    except Exception as exc:
        raise GenerationError(f"No se pudo renderizar el blog: {exc}") from exc


def write_local_artifact(relative_path: str, html_content: str) -> Path:
    base_dir = settings.OUTPUT_DIR / "landing-Vio"
    target = (base_dir / relative_path).resolve()
    if not target.is_relative_to(base_dir.resolve()):
        raise GenerationError("Ruta de salida inválida")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html_content, encoding="utf-8")
    return target
