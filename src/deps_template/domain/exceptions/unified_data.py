from .base import NotFoundError

__all__ = ["UnifiedDataNotFoundError"]


class UnifiedDataNotFoundError(NotFoundError):
    code = "unified_data_not_found"

    def __init__(self, id_):
        super().__init__(f"Unified data for document with id: `{id_}` not found")
