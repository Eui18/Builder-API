from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.site import SiteStatus

SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


class PageCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Título de la página")
    slug: str = Field(
        ...,
        min_length=1,
        max_length=100,
        pattern=SLUG_PATTERN,
        description="Nombre del archivo sin extensión. 'index' es la página de inicio",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=50_000,
        description="Texto de la página. Una línea en blanco separa los párrafos",
    )

    @field_validator("title", "content")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("No puede estar vacío")
        return value


class SiteCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Nombre del sitio")
    description: str | None = Field(None, max_length=300, description="Descripción corta")
    template_html: str | None = Field(
        None,
        max_length=100_000,
        description="Plantilla Jinja2 opcional. Si se omite, se usa la plantilla por defecto",
    )
    pages: list[PageCreate] = Field(..., min_length=1, max_length=50)

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "Sitio del Club de Ciencias",
                    "description": "Sitio informativo del club de ciencias",
                    "template_html": None,
                    "pages": [
                        {
                            "title": "Inicio",
                            "slug": "index",
                            "content": "Bienvenidos al club de ciencias.\n\nAquí encontrarás nuestras actividades.",
                        },
                        {
                            "title": "Contacto",
                            "slug": "contacto",
                            "content": "Escríbenos a club@example.com",
                        },
                    ],
                }
            ]
        }
    )

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El nombre no puede estar vacío")
        return value

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def validate_pages(self) -> "SiteCreate":
        slugs = [page.slug for page in self.pages]
        if len(slugs) != len(set(slugs)):
            raise ValueError("Los slugs de las páginas deben ser únicos")
        if "index" not in slugs:
            raise ValueError("Debe existir una página con slug 'index' (página de inicio)")
        return self


class SiteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str | None
    status: SiteStatus
    pages_count: int
    output_path: str | None
    files: list[str]
    error_message: str | None
    created_at: datetime
    generated_at: datetime | None


class SiteStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: SiteStatus
    error_message: str | None
    created_at: datetime
    generated_at: datetime | None