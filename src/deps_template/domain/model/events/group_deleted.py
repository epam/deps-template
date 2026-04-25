from dataclasses import dataclass

from deps_message_flow.events.common import DomainEvent

__all__ = ["TemplateGroupDeleted"]


@dataclass
class TemplateGroupDeleted(DomainEvent):
    group_id: str
    tenant_id: str
