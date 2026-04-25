from dataclasses import dataclass

__all__ = ["VersionDeleted"]


@dataclass
class VersionDeleted:
    version_id: str
    template_id: str
