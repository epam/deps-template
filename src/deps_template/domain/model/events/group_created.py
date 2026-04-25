from dataclasses import dataclass

from deps_message_flow.events.common import DomainEvent

__all__ = ["TemplateGroupCreated", "DefaultTemplateGroupCreated"]


@dataclass
class TemplateGroupCreated(DomainEvent):
    group_id: str
    tenant_id: str


@dataclass
class DefaultTemplateGroupCreated(DomainEvent):
    group_id: str
    tenant_id: str
