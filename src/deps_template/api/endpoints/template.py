from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Response, status

from deps_template.api.auth import get_current_user_tenant
from deps_template.api.serializers import (
    CreateTemplateFromRequest,
    CreateTemplateRequest,
    CreateTemplateResponse,
    GetTemplateResponse,
)
from deps_template.application import TemplateService
from deps_template.containers import Containers

from .endpoint_marker import MarkerRoute
from .endpoint_visibility import Visibility

__all__ = ["templates_router"]
templates_router = APIRouter(prefix="/templates", tags=["Templates"], route_class=MarkerRoute)


@templates_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=CreateTemplateResponse,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def create_template(
    template_request: CreateTemplateRequest,
    current_tenant: str = Depends(get_current_user_tenant),
    template_service: TemplateService = Depends(Provide[Containers.application.template]),
):
    template = template_service.create_template(
        name=template_request.name,
        language=template_request.language,
        engine=template_request.engine,
        tenant_id=current_tenant,
        template_id=template_request.template_id,
        group_id=template_request.group_id,
        description=template_request.description,
    )
    return CreateTemplateResponse.from_model(template)


@templates_router.post(
    "/from",
    status_code=status.HTTP_201_CREATED,
    response_model=CreateTemplateResponse,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def create_template_from(
    template_request: CreateTemplateFromRequest,
    current_tenant: str = Depends(get_current_user_tenant),
    template_service: TemplateService = Depends(Provide[Containers.application.template]),
):
    template = template_service.create_from(
        src_template_id=template_request.src_template_id,
        name=template_request.name,
        language=template_request.language,
        engine=template_request.engine,
        template_id=template_request.template_id,
        tenant_id=current_tenant,
        group_id=template_request.group_id,
        description=template_request.description,
    )
    return CreateTemplateResponse.from_model(template)


@templates_router.delete(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def delete_templates(
    template_ids: list[str],
    current_tenant: str = Depends(get_current_user_tenant),
    template_service: TemplateService = Depends(Provide[Containers.application.template]),
):
    template_service.delete_templates(template_ids, current_tenant)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@templates_router.delete(
    "/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def delete_template(
    template_id: str,
    current_tenant: str = Depends(get_current_user_tenant),
    template_service: TemplateService = Depends(Provide[Containers.application.template]),
):
    template_service.delete_template(template_id, current_tenant)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@templates_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[GetTemplateResponse],
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def get_templates(
    current_tenant: str = Depends(get_current_user_tenant),
    template_service: TemplateService = Depends(Provide[Containers.application.template]),
):
    return [
        GetTemplateResponse.from_model(template)
        for template in template_service.all_templates_of_tenant(current_tenant)
    ]


@templates_router.get(
    "/{template_id}",
    status_code=status.HTTP_200_OK,
    response_model=GetTemplateResponse,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def get_templates_by_id(
    template_id: str,
    current_tenant: str = Depends(get_current_user_tenant),
    template_service: TemplateService = Depends(Provide[Containers.application.template]),
):
    template = template_service.get_template_of_id(template_id, current_tenant)
    return GetTemplateResponse.from_model(template)
