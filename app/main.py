from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app import models  # noqa: F401  (importarlo registra la tabla "sites")
from app.config import settings
from app.controllers import site_controller
from app.database import Base, engine
from app.exceptions import BuilderError


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Builder API del CMS: genera sitios web estáticos (HTML) a partir de "
        "contenido y una plantilla, y registra los sitios generados."
    ),
    lifespan=lifespan,
)

app.include_router(site_controller.router)


@app.exception_handler(BuilderError)
async def builder_error_handler(_: Request, exc: BuilderError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(SQLAlchemyError)
async def database_error_handler(_: Request, exc: SQLAlchemyError):
    return JSONResponse(
        status_code=500, content={"detail": "Error al acceder a la base de datos"}
    )


@app.get("/health", tags=["Health"], summary="Estado del servicio")
def health():
    return {"status": "ok", "service": settings.APP_NAME}