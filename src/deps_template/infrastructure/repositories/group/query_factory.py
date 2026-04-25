from sqlalchemy import Column, and_, delete, insert, select, update
from sqlalchemy.sql import Delete, Insert, Select, Update

from deps_template.infrastructure.tables import group_table


class GroupQueryFactory:
    def __init__(self) -> None:
        self._group_table = group_table

    @property
    def group_columns(self) -> list[Column]:
        return [
            self._group_table.c.id,
            self._group_table.c.tenant_id,
            self._group_table.c.name,
            self._group_table.c.order,
            self._group_table.c.is_default,
        ]

    def select_groups(self, tenant_id: str) -> Select:
        return select(self.group_columns).where(self._group_table.c.tenant_id == tenant_id)

    def select_group(self, group_id: str, tenant_id: str) -> Select:
        return select(self.group_columns).where(
            and_(
                self._group_table.c.tenant_id == tenant_id,
                self._group_table.c.id == group_id,
            )
        )

    def select_default_group(self, tenant_id: str) -> Select:
        return select(self.group_columns).where(
            and_(
                self._group_table.c.tenant_id == tenant_id,
                self._group_table.c.is_default.is_(True),
            )
        )

    def insert_group(self) -> Insert:
        return insert(self._group_table)

    def delete_group(self, group_id: str, tenant_id: str) -> Delete:
        return delete(self._group_table).where(
            and_(
                self._group_table.c.tenant_id == tenant_id,
                self._group_table.c.id == group_id,
            )
        )

    def update_group(self, group_id: str, tenant_id: str) -> Update:
        return update(self._group_table).where(
            and_(
                self._group_table.c.tenant_id == tenant_id,
                self._group_table.c.id == group_id,
            )
        )
