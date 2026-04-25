from typing import Any, Union

from sqlalchemy.engine.base import Connection

from deps_template.domain.exceptions import VersionNotFoundError
from deps_template.domain.interfaces.repositories import IVersionRepository
from deps_template.domain.model import Version
from deps_template.extras.datasource import Database

from .mapper import VersionMapper
from .query_factory import VersionQueryFactory

__all__ = ["VersionRepository"]


class VersionRepository(IVersionRepository):
    def __init__(self, database: Database) -> None:
        self.db = database
        self._query_factory = VersionQueryFactory()

    def all_versions_of_template(self, template_id: str) -> list[Version]:
        with self.db.connection() as conn:
            if rows := conn.execute(self._query_factory.select_all_versions(), template_id=template_id).fetchall():
                return [VersionMapper.from_dict(row.to_jsonb) for row in rows]

            return rows

    def version_of_id(self, version_id: str, template_id: str) -> Version:
        with self.db.connection() as conn:
            if row := conn.execute(
                self._query_factory.select_version(), version_id=version_id, template_id=template_id
            ).fetchone():
                return VersionMapper.from_dict(row.to_jsonb)

            raise VersionNotFoundError(f"Version with id: `{version_id}` not found")

    def newest_version_of_template(self, template_id: str) -> Version:
        with self.db.connection() as conn:
            if row := conn.execute(self._query_factory.select_newest_version(), template_id=template_id).fetchone():
                return VersionMapper.from_dict(row.to_jsonb)

            raise VersionNotFoundError(f"There are not versions for template with id '{template_id}' yet")

    def versions_of_ids(self, version_ids: list[str], template_id: str) -> list[Version]:
        with self.db.connection() as conn:
            if not (
                raw_response := conn.execute(
                    self._query_factory.select_versions_by_ids(),
                    version_ids=tuple(version_ids),
                    template_id=template_id,
                ).fetchall()
            ):
                raise VersionNotFoundError(f"Versions with {version_ids=} not found.")
            response = [rr.to_jsonb for rr in raw_response]
            if ids := set(version_ids).difference({rr["id"] for rr in response}):
                raise VersionNotFoundError(f"Versions with {ids=} not found")
            return [VersionMapper.from_dict(row) for row in response]

    def save(self, version: Version) -> None:
        version_dict = VersionMapper.to_dict(version)
        with self.db.connection() as conn:
            if self._version_exists(conn, version.id(), version.template_id()):
                self._delete_version(conn, version)
                self._store_version(conn, version_dict)
            else:
                self._store_version(conn, version_dict)

    def save_all(self, versions: list[Version]) -> None:
        if versions:
            template_id = versions[0].template_id()
            version_dict = VersionMapper.to_dicts(versions)
            new_version_ids = {version.id() for version in versions}
            with self.db.connection() as conn:
                stored_version_ids = self._find_stored_versions(conn, new_version_ids, template_id)
                self._delete_version_batch(conn, stored_version_ids, template_id)
                self._store_version_batch(conn, version_dict)

    def delete(self, version: Version) -> None:
        with self.db.connection() as conn:
            self._delete_version(conn, version)
            version.delete()

    def delete_all(self, versions: list[Version]) -> None:
        if versions:
            template_id = versions[0].template_id()
            versions_ids_to_be_removed = {version.id() for version in versions}
            with self.db.connection() as conn:
                conn.execute(self._query_factory.delete_version_batch(versions_ids_to_be_removed, template_id))

            for version in versions:
                version.delete()

    def _delete_version(self, conn: Connection, version: Version) -> None:
        conn.execute(self._query_factory.delete_version(version.id(), version.template_id()))

    def _version_exists(self, conn: Connection, version_id: str, template_id: str) -> bool:
        return bool(conn.execute(self._query_factory.select_version_id_by(version_id, template_id)).fetchone())

    def _store_version(self, conn: Connection, version_dict: dict[str, Any]) -> None:
        self._store(conn, version_dict["version"], version_dict["reference_pages"], version_dict["markups"])

    def _store_version_batch(self, conn, version_dict: dict[str, Any]) -> None:
        self._store(conn, version_dict["versions"], version_dict["reference_pages"], version_dict["markups"])

    def _find_stored_versions(self, conn: Connection, new_version_ids: set[str], template_id: str) -> set[str]:
        rows = conn.execute(self._query_factory.select_version_id_batch_by(new_version_ids, template_id)).fetchall()

        return {row["id"] for row in rows}

    def _delete_version_batch(self, conn: Connection, stored_version_ids: set[str], template_id: str) -> None:
        if stored_version_ids:
            conn.execute(self._query_factory.delete_version_batch(stored_version_ids, template_id))

    def _store(
        self,
        conn: Connection,
        versions: Union[dict[str, Any], list[dict[str, Any]]],
        reference_pages: list[dict[str, Any]],
        markups: list[dict[str, Any]],
    ) -> None:
        conn.execute(self._query_factory.insert_version(), versions)
        conn.execute(self._query_factory.insert_reference_pages(), reference_pages)
        if markups:
            conn.execute(self._query_factory.insert_markups(), markups)
