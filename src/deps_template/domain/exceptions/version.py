from .base import NotFoundError

__all__ = ["VersionNotFoundError"]


class VersionNotFoundError(NotFoundError):
    code = "version_not_found"
