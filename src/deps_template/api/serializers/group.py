from pydantic import Field

from deps_template.domain.model import Group

from .configured_base_serializer import ConfiguredBaseSerializer

__all__ = [
    "CreateGroupRequest",
    "CreateGroupResponse",
    "GetGroupResponse",
    "ChangeGroupOrderRequest",
    "ChangeGroupNameRequest",
]


class CreateGroupRequest(ConfiguredBaseSerializer):
    name: str = Field(max_length=50)


class CreateGroupResponse(ConfiguredBaseSerializer):
    group_id: str = Field(alias="groupId")

    @classmethod
    def from_model(cls, group: Group) -> "CreateGroupResponse":
        return cls(group_id=group.id())


class GetGroupResponse(ConfiguredBaseSerializer):
    id: str
    name: str
    order: int
    is_default: bool = Field(alias="isDefault")

    @classmethod
    def from_model(cls, group: Group) -> "GetGroupResponse":
        return cls(
            id=group.id(),
            name=group.name,
            order=group.order,
            is_default=group.is_default,
        )


class ChangeGroupOrderRequest(ConfiguredBaseSerializer):
    order: int


class ChangeGroupNameRequest(ConfiguredBaseSerializer):
    name: str
