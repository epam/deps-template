from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Response, status

from deps_template.api.auth import get_current_user_tenant
from deps_template.api.serializers import (
    ChangeGroupNameRequest,
    ChangeGroupOrderRequest,
    CreateGroupRequest,
    CreateGroupResponse,
    GetGroupResponse,
)
from deps_template.application import GroupService
from deps_template.containers import Containers

from .endpoint_marker import MarkerRoute
from .endpoint_visibility import Visibility

__all__ = ["groups_router"]

groups_router = APIRouter(prefix="/groups", tags=["Groups"], route_class=MarkerRoute)


@groups_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=CreateGroupResponse,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def create_group(
    group_request: CreateGroupRequest,
    current_tenant: str = Depends(get_current_user_tenant),
    group_service: GroupService = Depends(Provide[Containers.application.group]),
):
    group = group_service.create_group(
        name=group_request.name,
        tenant_id=current_tenant,
    )
    return CreateGroupResponse.from_model(group)


@groups_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[GetGroupResponse],
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def get_groups(
    current_tenant: str = Depends(get_current_user_tenant),
    group_service: GroupService = Depends(Provide[Containers.application.group]),
):
    groups = group_service.all_groups_of_tenant(current_tenant)
    return [GetGroupResponse.from_model(group) for group in groups]


@groups_router.delete(
    "/{group_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def delete_group(
    group_id: str,
    current_tenant: str = Depends(get_current_user_tenant),
    group_service: GroupService = Depends(Provide[Containers.application.group]),
):
    group_service.delete_group(group_id, current_tenant)


@groups_router.put(
    "/{group_id}/order",
    status_code=status.HTTP_200_OK,
    response_model=GetGroupResponse,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def change_group_order(
    group_id: str,
    order_request: ChangeGroupOrderRequest,
    group_service: GroupService = Depends(Provide[Containers.application.group]),
    current_tenant: str = Depends(get_current_user_tenant),
):
    group = group_service.change_group_order(
        group_id=group_id,
        new_order=order_request.order,
        tenant_id=current_tenant,
    )
    return GetGroupResponse.from_model(group)


@groups_router.put(
    "/{group_id}/name",
    status_code=status.HTTP_200_OK,
    response_model=GetGroupResponse,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def change_group_name(
    group_id: str,
    group_request: ChangeGroupNameRequest,
    group_service: GroupService = Depends(Provide[Containers.application.group]),
    current_tenant: str = Depends(get_current_user_tenant),
):
    group = group_service.change_group_name(
        group_id=group_id,
        tenant_id=current_tenant,
        name=group_request.name,
    )
    return GetGroupResponse.from_model(group)
