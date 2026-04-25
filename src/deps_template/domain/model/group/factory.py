from typing import Optional

from ..events import DefaultTemplateGroupCreated, TemplateGroupCreated
from ..shared import EntityId, TenantId
from .group import Group

__all__ = ["GroupFactory"]


class GroupFactory:
    @staticmethod
    def make(
        tenant_id: str,
        name: str,
        order: Optional[int] = None,
        is_default: bool = False,
        group_id: Optional[str] = None,
    ) -> Group:
        group_id_entity = EntityId(group_id)
        events = [TemplateGroupCreated(group_id=group_id_entity(), tenant_id=tenant_id)]
        if is_default:
            events.append(DefaultTemplateGroupCreated(group_id=group_id_entity(), tenant_id=tenant_id))  # type: ignore
        return Group(
            id_=group_id_entity,
            tenant_id=TenantId(tenant_id),
            name=name,
            order=order,
            is_default=is_default,
            events=events,
        )
