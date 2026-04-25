from typing import Optional

from sqlalchemy import asc
from sqlalchemy.exc import DatabaseError

from deps_template.domain.exceptions import GroupAlreadyExistsError, GroupNotFoundError
from deps_template.domain.interfaces.repositories import IGroupRepository
from deps_template.domain.model import Group
from deps_template.extras.datasource import Database
from deps_template.infrastructure.tables import group_table

from .mapper import GroupMapper
from .query_factory import GroupQueryFactory

__all__ = ["GroupRepository"]


UNIQUE_VIOLATION_PGCODE = "23505"


class GroupRepository(IGroupRepository):
    def __init__(self, database: Database) -> None:
        self.db = database
        self._query_factory = GroupQueryFactory()

    def save(self, group: Group) -> None:
        raw_group = GroupMapper.to_dict(group)

        with self.db.connection() as conn:
            try:
                conn.execute(self._query_factory.insert_group(), raw_group)
            except DatabaseError as err:
                if err.orig.pgcode == UNIQUE_VIOLATION_PGCODE:
                    raise GroupAlreadyExistsError(group.id())
                raise

    def group_of_id(self, group_id: str, tenant_id: str) -> Group:
        with self.db.connection() as conn:
            group = conn.execute(self._query_factory.select_group(group_id, tenant_id)).fetchone()
            if not group:
                raise GroupNotFoundError(group_id)
            return GroupMapper.from_dict(group)

    def all_groups_of_tenant(self, tenant_id: str) -> list[Group]:
        query = self._query_factory.select_groups(tenant_id).order_by(asc(group_table.c.order))
        with self.db.connection() as conn:
            groups = conn.execute(query).fetchall()
            return [GroupMapper.from_dict(group) for group in groups]

    def delete(self, group: Group) -> None:
        with self.db.connection() as conn:
            res = conn.execute(self._query_factory.delete_group(group.id(), group.tenant_id()))
            if res.rowcount == 0:
                raise GroupNotFoundError(group.id())
            group.delete()

    def find_default_group_of_tenant(self, tenant_id: str) -> Optional[Group]:
        with self.db.connection() as conn:
            group = conn.execute(self._query_factory.select_default_group(tenant_id)).fetchone()
            if not group:
                return None
            return GroupMapper.from_dict(group)

    def update(self, group: Group) -> None:
        raw_group = GroupMapper.to_dict(group)
        with self.db.connection() as conn:
            res = conn.execute(
                self._query_factory.update_group(raw_group.pop("id"), raw_group.pop("tenant_id")),
                raw_group,
            )
            if res.rowcount == 0:
                raise GroupNotFoundError(group.id())
