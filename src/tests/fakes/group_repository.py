import itertools
from typing import Optional

from deps_template.domain.exceptions import GroupNotFoundError
from deps_template.domain.interfaces.repositories import IGroupRepository
from deps_template.domain.model import Group

__all__ = ["FakeGroupRepository"]


class FakeGroupRepository(IGroupRepository):
    def __init__(self):
        self._db: dict[tuple[str, str], Group] = {}
        self._order_count = itertools.count(start=1)

    def all_groups_of_tenant(self, tenant_id: str) -> list[Group]:
        groups = [group for group in self._db.values() if group.tenant_id() == tenant_id]
        groups.sort(key=lambda group: group.order)
        return groups

    def find_default_group_of_tenant(self, tenant_id: str) -> Optional[Group]:
        return next((group for group in self._db.values() if group.tenant_id() == tenant_id and group.is_default), None)

    def group_of_id(self, group_id: str, tenant_id: str) -> Group:
        group = self._db.get((group_id, tenant_id))
        if not group:
            raise GroupNotFoundError(group_id)

        return group

    def save(self, group: Group) -> None:
        if not group.order:
            group.order = next(self._order_count)
        self._db[(group.id(), group.tenant_id())] = group

    def delete(self, group: Group) -> None:
        group = self._db.pop((group.id(), group.tenant_id()))
        group.delete()

    def update(self, group: Group) -> None:
        old_group = self._db.get((group.id(), group.tenant_id()))
        if not old_group:
            raise GroupNotFoundError(group.id())
        self._db[(group.id(), group.tenant_id())] = group
