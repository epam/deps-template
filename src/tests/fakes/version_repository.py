from copy import copy

from deps_template.domain.exceptions import VersionNotFoundError
from deps_template.domain.interfaces.repositories import IVersionRepository
from deps_template.domain.model import Version

__all__ = ["FakeVersionRepository"]


class FakeVersionRepository(IVersionRepository):
    def __init__(self):
        self._db: dict[tuple[str, str], Version] = {}

    def all_versions_of_template(self, template_id: str) -> list[Version]:
        return list(filter(lambda v: v.template_id() == template_id, self._db.values()))

    def version_of_id(self, version_id: str, template_id: str) -> Version:
        version = self._db.get((version_id, template_id))
        if not version:
            raise VersionNotFoundError(version_id)

        return version

    def versions_of_ids(self, version_ids: list[str], template_id: str) -> list[Version]:
        return [self.version_of_id(version_id, template_id) for version_id in version_ids]

    def save(self, version: Version) -> None:
        self._db[(version.id(), version.template_id())] = version

    def save_all(self, versions: list[Version]) -> None:
        for version in versions:
            self.save(version)

    def delete(self, version: Version) -> None:
        try:
            version = self._db.pop((version.id(), version.template_id()))
            version.delete()
        except KeyError:
            pass

    def delete_all(self, versions: list[Version]) -> None:
        db_copy = copy(self._db)
        for version in versions:
            del db_copy[(version.id(), version.template_id())]
            version.delete()

        self._db = db_copy
