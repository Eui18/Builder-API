# CMS Builder API

Servicio encargado de generar vistas previas y construir los archivos HTML de la landing page y el blog administrados por CMS Core.

Builder API recibe el contenido desde CMS Core, lo procesa mediante plantillas HTML y permite publicar los archivos en el repositorio configurado de GitHub.

Forma parte de una arquitectura modular compuesta por tres APIs independientes.

## Tecnologías

- Python 3.11+
- FastAPI
- Uvicorn
- SQLAlchemy
- PostgreSQL
- Jinja2
- Pydantic
- HTTPX
- python-dotenv

## Responsabilidades

### Generación de landing
- Recibir las secciones administradas desde CMS Core.
- Procesar el contenido mediante plantillas HTML.
- Generar una vista previa.
- Construir el archivo HTML para publicación.

### Generación de blog
- Recibir las publicaciones administradas desde CMS Core.
- Procesar las entradas mediante plantillas HTML.
- Generar una vista previa.
- Construir el archivo HTML del blog.

### Publicación
- Guardar los archivos generados localmente.
- Actualizar los archivos correspondientes en el repositorio GitHub configurado.
- Registrar el historial de compilaciones y publicaciones.
- Reportar errores cuando no sea posible completar una publicación.

### Integración con Metrics API
Builder puede insertar un script de seguimiento en los archivos HTML publicados para enviar eventos de navegación a Metrics API.

## Arquitectura

El servicio mantiene una separación de responsabilidades:

| Componente | Responsabilidad |
|---|---|
| Controllers | Exponen los endpoints de generación y publicación. |
| Services | Coordinan la compilación y publicación. |
| HTML Generator | Procesa las plantillas y genera el HTML. |
| Deploy Service | Actualiza los archivos del repositorio GitHub. |
| Models | Definen los registros de compilación. |
| Schemas | Validan las solicitudes y respuestas. |

## Estructura del proyecto

```text
Builder-API/
├── app/
│   ├── controllers/
│   │   └── site_controller.py
│   ├── services/
│   │   ├── html_generator.py
│   │   ├── site_service.py
│   │   └── deploy_service.py
│   ├── models/
│   ├── schemas/
│   ├── config.py
│   ├── dependencies.py
│   ├── database.py
│   ├── exceptions.py
│   └── main.py
├── templates/
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

## Instalación y ejecución

### Requisitos
- Python 3.11 o superior.
- PostgreSQL.
- Credenciales de servicio para la comunicación con CMS Core.
- Token de GitHub para habilitar la publicación remota.

### 1. Clonar el repositorio

```bash
git clone https://github.com/Eui18/Builder-API.git
cd Builder-API
```

### 2. Crear entorno virtual

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear `.env` a partir de `.env.example`:

```bash
copy .env.example .env
```

Configurar:

```env
DATABASE_URL=postgresql+psycopg2://usuario:contrasena@localhost:5432/builder_db

OUTPUT_DIR=output

API_KEY=tu_builder_api_key

METRICS_INGEST_URL=http://localhost:8002/api/v1/events

GITHUB_TOKEN=tu_github_token
GITHUB_REPO=Eui18/landing-Vio
GITHUB_BRANCH=main
```

`METRICS_INGEST_URL` permite configurar el destino de los eventos de navegación.

`GITHUB_TOKEN`, `GITHUB_REPO` y `GITHUB_BRANCH` permiten configurar la publicación remota.

No subir el archivo `.env` ni compartir tokens privados.

### 5. Ejecutar la API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

## Endpoints

Todos los endpoints de compilación requieren autenticación mediante el encabezado `X-API-Key`.

### Landing

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/api/v1/build/landing/preview` | Generar vista previa de la landing. |
| POST | `/api/v1/build/landing/publish` | Generar y publicar la landing. |

### Blog

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/api/v1/build/blog/preview` | Generar vista previa del blog. |
| POST | `/api/v1/build/blog/publish` | Generar y publicar el blog. |

### Historial y estado

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/v1/build/history` | Consultar historial de compilaciones. |
| GET | `/health` | Comprobar disponibilidad del servicio. |

## Flujo de integración

1. El usuario realiza cambios desde el panel CMS.
2. CMS Core valida y almacena el contenido.
3. CMS Core envía los datos a Builder API.
4. Builder API procesa las plantillas HTML.
5. El servicio puede generar una vista previa.
6. Cuando se solicita publicar, Builder genera los archivos y ejecuta el despliegue configurado.
7. Los archivos actualizados quedan disponibles en el destino de publicación.

## Integración con Metrics API

Cuando se configura `METRICS_INGEST_URL`, Builder puede insertar el código de seguimiento en el HTML publicado.

Los eventos de navegación se envían a Metrics API utilizando el identificador de proyecto correspondiente:

- `landing`
- `blog`

La recepción y consulta de estadísticas son responsabilidad de Metrics API.

## Publicación en GitHub

La publicación remota utiliza la API de contenidos de GitHub para crear o actualizar archivos en el repositorio y rama configurados.

Se necesita:
- Un token de GitHub con permisos suficientes sobre el repositorio.
- El repositorio correcto.
- La rama de destino.
- La configuración de GitHub Pages si se desea servir el contenido mediante esa plataforma.

Si faltan las credenciales de publicación, el servicio devuelve un error en lugar de simular una publicación exitosa.

## Pruebas

Ejecutar:

```bash
pytest
```

## Documentación

Con el servicio en ejecución:

- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Consideraciones

- Builder API no administra usuarios ni contenido editorial.
- CMS Core es responsable de administrar el contenido.
- Builder API se encarga de generar y publicar los archivos.
- Metrics API procesa los eventos de navegación.
- La publicación real depende de las credenciales y configuración del destino.