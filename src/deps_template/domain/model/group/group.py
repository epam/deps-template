from typing import Optional

from deps_template.domain.guards import Guard, ImmutableCheck

from ..events import TemplateGroupDeleted
from ..shared import EntityId, TenantId
from ..template import Template

__all__ = ["Group"]


class Group:
    id = Guard[EntityId](EntityId, ImmutableCheck())
    tenant_id = Guard[TenantId](TenantId, ImmutableCheck())
    name = Guard[str](str)
    is_default = Guard[bool](bool, ImmutableCheck())

    def __init__(
        self,
        id_: EntityId,
        tenant_id: TenantId,
        name: str,
        order: Optional[int] = None,
        is_default: bool = False,
        *,
        events: Optional[list] = None,
    ) -> None:
        self.id = id_
        self.tenant_id = tenant_id
        self.name = name
        self.order = order
        self.is_default = is_default
        self._events = events or []

    def add_template(self, template: Template) -> None:
        template.add_to_group(self.id())

    def change_name(self, name: str) -> None:
        self.name = name

    def change_order(self, order: int) -> None:
        self.order = order

    def delete(self) -> None:
        self._events.append(TemplateGroupDeleted(group_id=self.id(), tenant_id=self.tenant_id()))

    @property
    def events(self) -> list:
        return self._events
