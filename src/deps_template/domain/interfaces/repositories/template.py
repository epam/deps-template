from typing import Iterable, Optional, Protocol

from deps_template.domain.model import Template

__all__ = ["ITemplateRepository", "__NOTSET__"]
__NOTSET__ = object()


class ITemplateRepository(Protocol):
    def all_templates_of_tenant(
        self,
        tenant_id: str,
        group_id: Optional[str] = __NOTSET__,  # type: ignore
    ) -> Iterable[Template]:
        pass

    def template_of_id(self, template_id: str, tenant_id: str) -> Template:
        pass

    def templates_of_ids(self, template_ids: set[str], tenant_id: str) -> list[Template]:
        pass

    def save(self, template: Template) -> None:
        pass

    def save_all(self, templates: list[Template]) -> None:
        pass

    def delete(self, template: Template) -> None:
        pass

    def delete_all(self, templates: list[Template]) -> None:
        pass

    def has_template(self, template_id: str, tenant_id: str) -> bool:
        pass
