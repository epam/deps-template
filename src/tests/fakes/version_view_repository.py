from typing import Any, Optional

from deps_template.domain.interfaces.repositories import IVersionViewRepository
from deps_template.domain.model import Version

__all__ = ["FakeVersionViewRepository"]


class FakeVersionViewRepository(IVersionViewRepository):
    def __init__(self, db: Optional[dict[tuple[str, str], Version]] = None) -> None:
        self._db: dict[tuple[str, str], Version] = db or {}

    def get_version_views_of_template(self, template_id: str) -> list[dict[str, Any]]:
        versions = [v for v in self._db.values() if v.template_id() == template_id]
        return [
            {"id": v.id(), "name": v.name, "createdAt": v.created_at, "description": v.description} for v in versions
        ]
