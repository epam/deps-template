from dataclasses import dataclass

__all__ = ["VersionCreated"]


@dataclass
class VersionCreated:
    version_id: str
    template_id: str
