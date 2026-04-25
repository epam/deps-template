from sqlalchemy.engine.result import RowProxy

from deps_template.domain.model import EntityId, Group, TenantId


class GroupMapper:
    @staticmethod
    def to_dict(group: Group) -> dict[str, str]:
        raw_group = {
            "id": group.id(),
            "tenant_id": group.tenant_id(),
            "name": group.name,
            "is_default": group.is_default,
        }
        if group.order:
            raw_group["order"] = group.order
        return raw_group

    @staticmethod
    def from_dict(raw_group: RowProxy) -> Group:
        return Group(
            id_=EntityId(raw_group["id"]),
            tenant_id=TenantId(raw_group["tenant_id"]),
            name=raw_group["name"],
            order=raw_group["order"],
            is_default=raw_group["is_default"],
        )
