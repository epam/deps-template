from typing import Optional, Protocol

from deps_template.domain.model import Group

__all__ = ["IGroupRepository"]


class IGroupRepository(Protocol):
    def save(self, group: Group) -> None:
        pass

    def group_of_id(self, group_id: str, tenant_id: str) -> Group:
        pass

    def find_default_group_of_tenant(self, tenant_id: str) -> Optional[Group]:
        pass

    def all_groups_of_tenant(self, tenant_id: str) -> list[Group]:
        pass

    def delete(self, group: Group) -> None:
        pass

    def update(self, group: Group) -> None:
        pass
