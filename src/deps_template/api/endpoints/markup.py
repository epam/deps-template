from dependency_injector.wiring import Provide, inject
from fastapi import Depends, status

from deps_template.api.auth import get_current_user_tenant
from deps_template.application import VersionService
from deps_template.containers import Containers

from ..serializers import AddMarkupRequest
from .endpoint_visibility import Visibility
from .template import templates_router

__all__: list[str] = []


@templates_router.put(
    "/{template_id}/versions/{version_id}/markups",
    status_code=status.HTTP_200_OK,
    openapi_extra={"visibility": Visibility.PUBLIC},
)
@inject
def add_markup(
    template_id: str,
    version_id: str,
    markups: AddMarkupRequest,
    current_tenant: str = Depends(get_current_user_tenant),
    version_service: VersionService = Depends(Provide[Containers.application.version]),
):
    version_service.save_markups(
        version_id=version_id,
        template_id=template_id,
        tenant_id=current_tenant,
        reference_page_id=markups.reference_page,
        markups=markups.markups,
        markup_types=markups.markup_types,
    )
