from typing import Any

from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.interfaces.repositories import (
    ITemplateRepository,
    IVersionViewRepository,
)

__all__ = ["VersionViewService"]


class VersionViewService:
    def __init__(
        self,
        version_view_repository: IVersionViewRepository,
        template_repository: ITemplateRepository,
    ) -> None:
        self._version_view_repository = version_view_repository
        self._template_repository = template_repository

    def get_version_views_of_template(self, template_id: str, tenant_id: str) -> list[dict[str, Any]]:
        self._check_template_existence(template_id=template_id, tenant_id=tenant_id)
        return self._version_view_repository.get_version_views_of_template(template_id)

    def _check_template_existence(
        self,
        template_id: str,
        tenant_id: str,
    ) -> None:
        if not self._template_repository.has_template(
            template_id=template_id,
            tenant_id=tenant_id,
        ):
            raise TemplateNotFoundError(template_id)
