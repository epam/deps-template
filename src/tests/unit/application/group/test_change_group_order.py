from uuid import uuid4

from deps_template.application import GroupService


def test_change_group_order(group_service: GroupService):
    name, order, tenant = uuid4().hex, 5, uuid4().hex

    group = group_service.create_group(name, tenant, order=order)

    assert group.order == 5

    updated_group = group_service.change_group_order(group.id(), new_order=10, tenant_id=tenant)

    assert updated_group.id() == group.id()
    assert updated_group.order == 10
