from uuid import uuid4

from deps_template.application import GroupService


def test_change_group_name(group_service: GroupService):
    name, order, tenant = uuid4().hex, 5, uuid4().hex

    group = group_service.create_group(name, tenant, order=order)

    assert group.name == name

    updated_name = uuid4().hex
    updated_group = group_service.change_group_name(group.id(), tenant_id=tenant, name=updated_name)

    assert updated_group.id() == group.id()
    assert updated_group.name == updated_name
