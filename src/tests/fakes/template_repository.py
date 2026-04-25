import datetime as dt
from copy import copy
from typing import Iterable, Optional

from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.interfaces.repositories import __NOTSET__, ITemplateRepository
from deps_template.domain.model import Template

__all__ = ["FakeTemplateRepository"]


class FakeTemplateRepository(ITemplateRepository):
    def __init__(self):
        self._db: dict[tuple[str, str], Template] = {}

    def all_templates_of_tenant(
        self,
        tenant_id: str,
        group_id: Optional[str] = __NOTSET__,  # type: ignore
    ) -> Iterable[Template]:
        templates = filter(lambda t: t.tenant_id() == tenant_id, self._db.values())
        if group_id is not __NOTSET__:
            res = []
            for template in templates:
                template_group = templates.group_id() if template.group_id else None
                if template_group == group_id:
                    res.append(template)
            return res
        return templates

    def template_of_id(self, template_id: str, tenant_id: str) -> Template:
        template = self._db.get((template_id, tenant_id))
        if not template:
            raise TemplateNotFoundError(template_id)

        return template

    def templates_of_ids(self, template_ids: set[str], tenant_id: str) -> list[Template]:
        return [self.template_of_id(template_id, tenant_id) for template_id in template_ids]

    def save(self, template: Template) -> None:
        self._db[(template.id(), template.tenant_id())] = template

    def save_all(self, templates: list[Template]) -> None:
        for template in templates:
            self.save(template)

    def delete(self, template: Template) -> None:
        template = self._db.pop((template.id(), template.tenant_id()))
        template.delete()

    def delete_all(self, templates: list[Template]) -> None:
        db_copy = copy(self._db)
        for template in templates:
            del db_copy[(template.id(), template.tenant_id())]
            template.delete()

        self._db = db_copy

    def has_template(self, template_id: str, tenant_id: str) -> bool:
        return (template_id, tenant_id) in self._db
