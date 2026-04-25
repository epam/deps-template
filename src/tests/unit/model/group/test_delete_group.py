import pytest

from deps_template.domain.model import Group, TemplateGroupDeleted


@pytest.mark.group
def test_delete_group(test_group: Group):
    test_group.events.clear()
    test_group.delete()

    assert 1 == len(test_group.events)

    event = test_group.events[0]

    assert isinstance(event, TemplateGroupDeleted)
    assert test_group.tenant_id() == event.tenant_id
    assert test_group.id() == event.group_id
