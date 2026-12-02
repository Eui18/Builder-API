from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi import status as http_status

from app.dependencies import get_site_service, verify_api_key
from app.models.site import SiteStatus
from app.schemas.site import SiteCreate, SiteResponse, SiteStatusResponse
from app.services.site_service import SiteService

router = APIRouter(
    prefix="/api/v1/sites",
    tags=["Sites"],
    dependencies=[Depends(verify_api_key)],
)


@router.post(
    "",
    response_model=SiteResponse,
    status_code=http_status.HTTP_201_CREATED,
    summary="Generar un sitio estático",
)
def create_site(data: SiteCreate, service: SiteService = Depends(get_site_service)):
    return service.create_site(data)


@router.get(
    "",
    response_model=list[SiteResponse],
    summary="Listar los sitios generados",
)
def list_sites(
    skip: int = Query(0, ge=0, description="Registros a omitir"),
    limit: int = Query(20, ge=1, le=100, description="Máximo de registros a devolver"),
    status_filter: SiteStatus | None = Query(
        None, alias="status", description="Filtrar por estado"
    ),
    service: SiteService = Depends(get_site_service),
):
    return service.list_sites(skip=skip, limit=limit, status=status_filter)


@router.get(
    "/{site_id}",
    response_model=SiteResponse,
    summary="Consultar un sitio generado",
)
def get_site(site_id: UUID, service: SiteService = Depends(get_site_service)):
    return service.get_site(str(site_id))


@router.get(
    "/{site_id}/status",
    response_model=SiteStatusResponse,
    summary="Consultar el estado de generación de un sitio",
)
def get_site_status(site_id: UUID, service: SiteService = Depends(get_site_service)):
    return service.get_site(str(site_id))