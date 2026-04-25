from typing import Any

from dependency_injector.wiring import Provide, inject
from fastapi import Depends, Response, status

from deps_template.api.auth import get_current_user_tenant
from deps_template.api.serializers import GetVersionResponse, RenameVersionRequest
from deps_template.application import VersionService, VersionViewService
from deps_template.containers import Containers

from .endpoint_visibility import Visibility
from .template import templates_router


@templates_router.get(
    "/{template_id}/versions",
    status_code=status.HTTP_200_OK,
    response_model=list[dict[str, Any]],
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def get_template_version_views(
    template_id: str,
    current_tenant: str = Depends(get_current_user_tenant),
    version_view_service: VersionViewService = Depends(Provide[Containers.application.version_view]),
):
    return version_view_service.get_version_views_of_template(
        template_id=template_id,
        tenant_id=current_tenant,
    )


@templates_router.get(
    "/{template_id}/versions/{version_id}",
    status_code=status.HTTP_200_OK,
    response_model=GetVersionResponse,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def get_template_version(
    template_id: str,
    version_id: str,
    current_tenant: str = Depends(get_current_user_tenant),
    version_service: VersionService = Depends(Provide[Containers.application.version]),
):
    version = version_service.get_version(
        version_id=version_id,
        template_id=template_id,
        tenant_id=current_tenant,
    )
    return GetVersionResponse.from_model(version)


@templates_router.delete(
    "/{template_id}/versions",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Versions"],
    response_class=Response,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def delete_versions(
    template_id: str,
    version_ids: list[str],
    current_tenant: str = Depends(get_current_user_tenant),
    version_service: VersionService = Depends(Provide[Containers.application.version]),
):
    version_service.delete_versions(template_id=template_id, tenant_id=current_tenant, version_ids=version_ids)


@templates_router.delete(
    "/{template_id}/versions/{version_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def delete_version(
    template_id: str,
    version_id: str,
    current_tenant: str = Depends(get_current_user_tenant),
    version_service: VersionService = Depends(Provide[Containers.application.version]),
):
    version_service.delete_version(template_id=template_id, version_id=version_id, tenant_id=current_tenant)


@templates_router.patch(
    "/{template_id}/versions/{version_id}/name",
    status_code=status.HTTP_200_OK,
    response_model=GetVersionResponse,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def rename_version(
    template_id: str,
    version_id: str,
    rename_version_request: RenameVersionRequest,
    version_service: VersionService = Depends(Provide[Containers.application.version]),
):
    version = version_service.rename_version(
        version_id=version_id,
        template_id=template_id,
        name=rename_version_request.name,
    )
    return GetVersionResponse.from_model(version)
