from dataclasses import dataclass

from deps_message_flow.events.common import DomainEvent

__all__ = ["OrganisationCreated"]


@dataclass
class OrganisationCreated(DomainEvent):
    id: str
    organisation_name: str
    personal: bool
