from uuid import uuid4

import pytest

from deps_template.domain.model import GroupFactory
from deps_template.domain.model.events import TemplateGroupCreated


@pytest.mark.group
def test_group_factory():
    tenant_id, name, order = (
        uuid4().hex,
        uuid4().hex,
        2,
    )
    group = GroupFactory.make(tenant_id, name, order)

    assert group.name == name
    assert group.order == order
    assert group.is_default is False
    assert len(group.events) == 1

    event = group.events[0]

    assert isinstance(event, TemplateGroupCreated)
    assert event.group_id == group.id()
    assert event.tenant_id == group.tenant_id()
