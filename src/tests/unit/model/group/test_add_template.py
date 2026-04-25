import pytest

from deps_template.domain.model import Group, Template


@pytest.mark.group
def test_add_template(test_group: Group, test_template: Template):
    prev_group = test_template.group_id

    test_group.add_template(test_template)

    assert test_group.id() == test_template.group_id()

    test_template.group_id = prev_group
