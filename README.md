# CMS Builder API

Segunda API del CMS (proyecto académico). Genera **sitios web estáticos (HTML)** a partir de contenido y una plantilla, los guarda en una carpeta de salida y registra cada sitio generado en PostgreSQL.

El CMS se compone de tres APIs independientes:

| API | Responsabilidad | Estado |
|-----|-----------------|--------|
| CMS Core API | Documentos, plantillas y reglas de negocio | Desarrollada (repo aparte) |
| **Builder API** | Generar sitios estáticos | **Este proyecto** |
| Metrics API | Métricas de navegación | Pendiente (no implementada) |

## Alcance y limitaciones

Incluido: recibir los datos de un sitio, generar HTML con una plantilla, guardar los archivos en disco, registrar y consultar los sitios y su estado, validaciones y manejo de errores.

**Fuera de alcance (limitaciones actuales):**

- No hay despliegue real: no se integra con Vercel, GitHub Pages, Google ni servidores externos. Los archivos solo se guardan en la carpeta `output/`.
- No hay integración automática con la CMS Core API: el contenido y la plantilla se envían en la petición. La integración se hará más adelante.
- No se implementa la Metrics API ni se inserta ningún script de métricas en los sitios.
- La generación es síncrona (la petición espera a que termine). Para sitios pequeños es suficiente.
- No hay migraciones (Alembic): la tabla se crea automáticamente al iniciar.
- No hay edición, regeneración ni borrado de sitios.

## Arquitectura

Capas: **Controller → Service → Repository**.

- `controllers/`: rutas HTTP, reciben y devuelven JSON.
- `services/`: reglas de negocio y generación de los archivos HTML.
- `repositories/`: acceso a PostgreSQL con SQLAlchemy.
- `models/`: tablas. `schemas/`: validación y respuestas (Pydantic).

## Estructura

```text
cms-builder-api/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── templates/default.html
└── app/
    ├── main.py, config.py, database.py, dependencies.py, exceptions.py
    ├── models/site.py
    ├── schemas/site.py
    ├── repositories/site_repository.py
    ├── services/html_generator.py, site_service.py
    └── controllers/site_controller.py
```

## Requisitos

- Python 3.12 o superior (el proyecto Core usa 3.15)
- PostgreSQL 14 o superior

## Instalación

```bash
# 1. Clonar el repositorio y entrar a la carpeta
cd cms-builder-api

# 2. Crear y activar el entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS

# 3. Instalar dependencias
pip install -r requirements.txt
```

## Configuración

1. Crear la base de datos (independiente de la del Core):

   ```bash
   psql -U postgres -c "CREATE DATABASE builder_db;"
   ```

2. Copiar el archivo de variables y editarlo:

   ```bash
   copy .env.example .env         # Windows
   cp .env.example .env           # Linux / macOS
   ```

   | Variable | Descripción |
   |----------|-------------|
   | `DATABASE_URL` | Conexión a PostgreSQL (`postgresql+psycopg2://usuario:password@host:puerto/base`) |
   | `OUTPUT_DIR` | Carpeta donde se guardan los sitios (por defecto `output`) |
   | `API_KEY` | Clave que los clientes envían en el header `X-API-Key` |

## Ejecución

```bash
uvicorn app.main:app --reload --port 8001
```

Se usa el puerto 8001 para no chocar con la CMS Core API (8000). La tabla `sites` se crea sola al iniciar.

- Swagger: http://127.0.0.1:8001/docs
- Health: http://127.0.0.1:8001/health

## Endpoints

Todos requieren el header `X-API-Key`, excepto `/health`.

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/v1/sites` | Genera un sitio estático |
| GET | `/api/v1/sites` | Lista los sitios (`skip`, `limit`, `status`) |
| GET | `/api/v1/sites/{site_id}` | Detalle de un sitio |
| GET | `/api/v1/sites/{site_id}/status` | Estado de generación |
| GET | `/health` | Estado del servicio |

Estados posibles: `generating`, `completed`, `failed`.

## Probar en Swagger

1. Abre http://127.0.0.1:8001/docs
2. Pulsa **Authorize**, escribe el valor de `API_KEY` de tu `.env` (por defecto `builder-dev-key`) y confirma.

### 1) Crear un sitio con la plantilla por defecto

`POST /api/v1/sites`

```json
{
  "name": "Sitio del Club de Ciencias",
  "description": "Sitio informativo del club de ciencias",
  "pages": [
    {
      "title": "Inicio",
      "slug": "index",
      "content": "Bienvenidos al club de ciencias.\n\nAquí encontrarás nuestras actividades."
    },
    {
      "title": "Contacto",
      "slug": "contacto",
      "content": "Escríbenos a club@example.com"
    }
  ]
}
```

Respuesta esperada (`201`):

```json
{
  "id": "0b1f6c1e-8a53-4c2e-9d57-3f2b6f0a1c11",
  "name": "Sitio del Club de Ciencias",
  "description": "Sitio informativo del club de ciencias",
  "status": "completed",
  "pages_count": 2,
  "output_path": "C:\\...\\cms-builder-api\\output\\0b1f6c1e-8a53-4c2e-9d57-3f2b6f0a1c11",
  "files": ["index.html", "contacto.html"],
  "error_message": null,
  "created_at": "2026-12-02T18:00:00.000000Z",
  "generated_at": "2026-12-02T18:00:00.100000Z"
}
```

Abre `output/<id>/index.html` en el navegador para ver el resultado.

### 2) Crear un sitio con plantilla propia

```json
{
  "name": "Sitio con plantilla propia",
  "template_html": "<html><head><title>{{ page.title }}</title></head><body><h1>{{ site.name }}</h1><nav>{% for p in pages %}<a href='{{ p.filename }}'>{{ p.title }}</a> {% endfor %}</nav><h2>{{ page.title }}</h2>{{ page.content_html }}</body></html>",
  "pages": [
    { "title": "Inicio", "slug": "index", "content": "Hola mundo" }
  ]
}
```

### 3) Listar sitios

`GET /api/v1/sites` (opcional: `status=completed`, `skip=0`, `limit=20`)

### 4) Consultar un sitio

`GET /api/v1/sites/{site_id}` con el `id` recibido al crearlo.

### 5) Consultar el estado

`GET /api/v1/sites/{site_id}/status`

```json
{
  "id": "0b1f6c1e-8a53-4c2e-9d57-3f2b6f0a1c11",
  "status": "completed",
  "error_message": null,
  "created_at": "2026-12-02T18:00:00.000000Z",
  "generated_at": "2026-12-02T18:00:00.100000Z"
}
```

### Pruebas de errores

| Prueba | Resultado esperado |
|--------|--------------------|
| Quitar la API key (Authorize > Logout) | `401` |
| `GET /api/v1/sites/00000000-0000-0000-0000-000000000000` | `404` |
| `GET /api/v1/sites/abc` | `422` (id no válido) |
| Crear un sitio sin página con slug `index` | `422` |
| Dos páginas con el mismo slug | `422` |
| Slug `Mi Página` (mayúsculas o espacios) | `422` |
| `template_html` con `"{% if %}"` | `422` (error de sintaxis de la plantilla) |

## Archivos generados y variables de plantilla

Cada sitio se guarda en `output/<id-del-sitio>/`, con un archivo `<slug>.html` por página.

Variables disponibles en una plantilla Jinja2:

| Variable | Contenido |
|----------|-----------|
| `site.name`, `site.description` | Datos del sitio |
| `page.title`, `page.slug` | Página que se está generando |
| `page.content_html` | Contenido de la página ya convertido a párrafos HTML |
| `pages` | Lista de páginas para el menú: `title`, `slug`, `filename` |
| `generated_at` | Fecha y hora de generación (UTC) |

## Formato de errores

Todos los errores propios responden `{"detail": "mensaje"}`. Los errores de validación de Pydantic (422) usan el formato estándar de FastAPI. Si la generación falla, el sitio queda registrado con estado `failed` y el mensaje de error se guarda en `error_message`; la respuesta incluye el id para consultarlo.

## Decisiones de diseño

- Una sola tabla (`sites`) y un solo recurso, para mantener el proyecto simple.
- Plantillas Jinja2 en modo sandbox con autoescape: una plantilla recibida por la API no puede ejecutar código del servidor, y el contenido se escapa para evitar inyección de HTML.
- Los slugs solo admiten `a-z`, `0-9` y `-`, lo que evita rutas peligrosas al escribir archivos.
- La carpeta de cada sitio usa su id (UUID), así no hay colisiones entre sitios con el mismo nombre.
- La plantilla se valida antes de guardar en la base de datos, para no registrar sitios con una plantilla inválida.

## Problemas frecuentes

- **`password authentication failed`**: revisa usuario y contraseña en `DATABASE_URL`.
- **`database "builder_db" does not exist`**: crea la base con el comando de la sección Configuración.
- **Error al instalar `psycopg2-binary`** con Python 3.15: usa un entorno con Python 3.12 o 3.13 si todavía no hay paquete compilado para esa versión.
- **`401`** en Swagger: pulsa Authorize y escribe la API key.