from uuid import uuid4

import pytest

from deps_template.domain.exceptions import GroupNotFoundError
from deps_template.domain.model import TenantId


@pytest.mark.group
class TestGroupRepository:
    def test_group_of_id__group_does_not_exist__not_found_raised(self, group_repository):
        with pytest.raises(GroupNotFoundError):
            group_repository.group_of_id("this-id-should-not-exist", "this-tenant")

    def test_group_of_id__group_exists__group_returned(self, group_repository, test_group):
        group_repository.save(test_group)
        group = group_repository.group_of_id(test_group.id(), test_group.tenant_id())

        assert group.id == test_group.id
        assert group.tenant_id == test_group.tenant_id
        assert group.name == test_group.name
        assert group.order == test_group.order
        assert group.is_default == test_group.is_default

    def test_delete__group_does_not_exist__not_found_raised(self, group_repository, test_group):
        with pytest.raises(GroupNotFoundError):
            group_repository.delete(test_group)

    def test_delete__group_exists__group_deleted(self, group_repository, test_group):
        group_repository.save(test_group)

        group_repository.delete(test_group)

        with pytest.raises(GroupNotFoundError):
            group_repository.group_of_id(test_group.id(), test_group.tenant_id())

    def test_update__group_does_not_exist__not_found_raised(self, group_repository, test_group):
        with pytest.raises(GroupNotFoundError):
            group_repository.update(test_group)

    def test_update__group_exists__group_updated(self, group_repository, test_group):
        group_repository.save(test_group)

        old_group = group_repository.group_of_id(test_group.id(), test_group.tenant_id())

        old_group.change_name("New cool name")
        old_group.change_order(1001)

        group_repository.update(old_group)

        new_group = group_repository.group_of_id(test_group.id(), test_group.tenant_id())

        assert new_group.id == test_group.id
        assert new_group.tenant_id == test_group.tenant_id
        assert new_group.name != test_group.name
        assert new_group.name == "New cool name"
        assert new_group.order != test_group.order
        assert new_group.order == 1001

    def test_find_default_group__group_returned(self, group_repository, group_factory):
        group = group_factory(is_default=True)
        group_repository.save(group)

        default_group = group_repository.find_default_group_of_tenant(group.tenant_id())

        assert default_group.id == group.id
        assert default_group.tenant_id == group.tenant_id

    def test_find_default_group__none_returned(self, group_repository, group_factory):
        default_group = group_repository.find_default_group_of_tenant("1")

        assert default_group is None

    def test_all_groups_of_tenant__returned_in_correct_order(self, group_repository, group_factory):
        tenant = uuid4().hex

        first, second = group_factory.build_batch(2, tenant_id=TenantId(tenant))

        group_repository.save(second)
        group_repository.save(first)

        result = group_repository.all_groups_of_tenant(tenant)

        assert [second.id, first.id] == [group.id for group in result]
