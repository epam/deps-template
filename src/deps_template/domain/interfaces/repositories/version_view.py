from typing import Any, Protocol

__all__ = ["IVersionViewRepository"]


class IVersionViewRepository(Protocol):
    def get_version_views_of_template(self, template_id: str) -> list[dict[str, Any]]:
        pass
