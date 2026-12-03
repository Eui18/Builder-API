from fastapi import APIRouter, Depends, Query

from app.dependencies import get_site_service, verify_api_key
from app.schemas.site import (
    BlogBuildIn,
    LandingBuildIn,
    PreviewResponse,
    PublishResponse,
    SiteBuildRecord,
)
from app.services.site_service import SiteService

router = APIRouter(
    prefix="/api/v1/build",
    tags=["Build & Publish"],
    dependencies=[Depends(verify_api_key)],
)


@router.post("/landing/preview", response_model=PreviewResponse)
def preview_landing(body: LandingBuildIn, service: SiteService = Depends(get_site_service)):
    return PreviewResponse(project="landing", html=service.preview_landing(body.sections))


@router.post("/landing/publish", response_model=PublishResponse)
def publish_landing(body: LandingBuildIn, service: SiteService = Depends(get_site_service)):
    return service.publish_landing(body.sections)


@router.post("/blog/preview", response_model=PreviewResponse)
def preview_blog(body: BlogBuildIn, service: SiteService = Depends(get_site_service)):
    return PreviewResponse(project="blog", html=service.preview_blog(body.posts))


@router.post("/blog/publish", response_model=PublishResponse)
def publish_blog(body: BlogBuildIn, service: SiteService = Depends(get_site_service)):
    return service.publish_blog(body.posts)


@router.get("/history", response_model=list[SiteBuildRecord])
def list_history(
    limit: int = Query(20, ge=1, le=100),
    service: SiteService = Depends(get_site_service),
):
    return service.list_history(limit=limit)
