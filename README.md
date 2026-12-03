# CMS Builder API (`Builder-API`)

Servicio encargado de compilar sitios web estáticos HTML mediante plantillas Jinja2, servir su vista previa controlada, inyectar el script de seguimiento de **Metrics API** y ejecutar el despliegue hacia destinos externos configurados.

## Tecnologías

- Python 3.11+ / FastAPI / Uvicorn
- SQLAlchemy 2.0 + PostgreSQL (`psycopg2-binary`)
- Jinja2 (`SandboxedEnvironment`) + Pydantic v2 + `httpx`
- Pruebas: `pytest`

## Estructura del proyecto

- `app/main.py`: inicialización FastAPI, creación de `OUTPUT_DIR` y tablas.
- `app/config.py`: configuración desde `.env`.
- `app/dependencies.py`: validación de `X-API-Key` e inyección de `SiteService`.
- `app/models/site.py`: modelo `Site` (`SiteStatus`, `DeploymentStatus`).
- `app/schemas/site.py`: esquemas `SiteCreate`, `SiteResponse` (incluye `preview_url`), `SiteStatusResponse`, `DeployRequest`, `DeployResponse`.
- `app/services/html_generator.py`: compilación Jinja2, conversión segura de texto a HTML, inyección de beacon hacia Metrics API y lectura segura de vista previa.
- `app/services/deploy_service.py`: despliegue a GitHub Pages (GitHub Contents API) o servidor externo.
- `app/services/site_service.py` y `app/controllers/site_controller.py`.
- `templates/default.html`: plantilla HTML por defecto.
- `tests/test_builder_api.py`.

## Instalación y ejecución local (puerto `8001`)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

## Variables de entorno (`.env.example`)

- `DATABASE_URL`: `postgresql+psycopg2://postgres:postgres@localhost:5432/builder_db`
- `OUTPUT_DIR`: carpeta local de salida (por defecto `output`).
- `API_KEY`: credencial obligatoria en header `X-API-Key`.
- `METRICS_INGEST_URL`: URL pública de ingesta de Metrics (ej. `http://localhost:8002/api/v1/events`). Si está definida, se inyecta automáticamente en cada HTML generado.
- `GITHUB_TOKEN`, `GITHUB_REPO`, `GITHUB_PAGES_BRANCH`: credenciales para despliegue real en GitHub Pages (`target=github_pages`).
- `EXTERNAL_DEPLOY_URL`, `EXTERNAL_DEPLOY_TOKEN`: endpoint y token Bearer para despliegue en servidor externo (`target=external_server`).

## Endpoints (`/api/v1/sites`, protegidos con `X-API-Key`)

- `POST /api/v1/sites`: genera un sitio estático (`status`: `completed` | `failed`).
- `GET /api/v1/sites`: lista sitios con paginación `skip`/`limit` y filtro `status`.
- `GET /api/v1/sites/{site_id}` y `/status`: detalle y estado de generación/despliegue.
- `GET /api/v1/sites/{site_id}/preview` y `/preview/{filename}`: vista previa HTML segura (valida estado `completed`, lista `site.files` y previene *path traversal*).
- `POST /api/v1/sites/{site_id}/deploy`: ejecuta publicación externa real; si faltan credenciales en `.env`, responde `424` sin simular éxito.
- `GET /health`: estado del servicio (público).

## Pruebas

```bash
pytest tests/test_builder_api.py -v
```