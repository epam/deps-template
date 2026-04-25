from typing import Protocol

from deps_template.domain.model import Version

__all__ = ["IVersionRepository"]


class IVersionRepository(Protocol):
    def all_versions_of_template(self, template_id: str) -> list[Version]:
        pass

    def version_of_id(self, version_id: str, template_id: str) -> Version:
        pass

    def versions_of_ids(self, version_ids: list[str], template_id: str) -> list[Version]:
        pass

    def save(self, version: Version) -> None:
        pass

    def save_all(self, versions: list[Version]) -> None:
        pass

    def delete(self, version: Version) -> None:
        pass

    def delete_all(self, versions: list[Version]) -> None:
        pass

    def newest_version_of_template(self, template_id: str) -> Version:
        pass
