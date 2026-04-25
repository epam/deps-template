import datetime as dt
from typing import Optional

from deps_template.domain.guards import Guard, ImmutableCheck, LengthCheck

from ..events import TemplateDeleted, VersionCreated
from ..shared import EntityId, TenantId
from ..version import *

__all__ = ["Template"]


class Template:
    id = Guard[EntityId](EntityId, ImmutableCheck())
    tenant_id = Guard[TenantId](TenantId, ImmutableCheck())
    name = Guard[str](str, ImmutableCheck())
    language = Guard[str](str, ImmutableCheck())
    engine = Guard[str](str, ImmutableCheck())
    description = Guard[str](str, ImmutableCheck(), LengthCheck(max_length=100))
    created_at = Guard[dt.datetime](dt.datetime, ImmutableCheck())

    def __init__(
        self,
        id_: EntityId,
        tenant_id: TenantId,
        name: str,
        language: str,
        engine: str,
        group_id: Optional[EntityId] = None,
        *,
        description: Optional[str] = None,
        created_at: Optional[dt.datetime] = None,
        events: Optional[list] = None,
    ) -> None:
        self.id = id_
        self.tenant_id = tenant_id
        self.name = name
        self.language = language
        self.engine = engine
        self.group_id = group_id
        self.created_at = created_at or dt.datetime.now(dt.timezone.utc)

        if description is not None:
            self.description = description

        self._events = events or []

    def __eq__(self, other: object) -> bool:
        return isinstance(other, self.__class__) and self.id == other.id

    @property
    def events(self) -> list:
        return self._events

    def create_version(self, name: str, *, description: Optional[str] = None) -> Version:
        version_id = EntityId()
        return Version(
            version_id,
            template_id=self.id,
            name=name,
            description=description,
            events=[
                VersionCreated(
                    version_id=version_id(),
                    template_id=self.id(),
                )
            ],
        )

    def delete(self) -> None:
        self._events.append(TemplateDeleted(template_id=self.id(), tenant_id=self.tenant_id()))

    def add_to_group(self, group_id: str) -> None:
        self.group_id = EntityId(group_id)
