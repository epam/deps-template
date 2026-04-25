from uuid import uuid4

import pytest

from deps_template.application import GroupService
from deps_template.domain.exceptions import BaseTemplateException, GroupNotFoundError
from deps_template.domain.model import Group, TemplateGroupDeleted
from tests.fakes import FakeDomainEventPublisher, FakeGroupRepository


@pytest.mark.group_service
def test_delete_group(
    test_group: Group,
    group_service: GroupService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_group_repository: FakeGroupRepository,
):
    test_group.events.clear()
    fake_group_repository.save(test_group)
    group_service.delete_group(
        group_id=test_group.id(),
        tenant_id=test_group.tenant_id(),
    )

    with pytest.raises(GroupNotFoundError):
        fake_group_repository.group_of_id(
            group_id=test_group.id(),
            tenant_id=test_group.tenant_id(),
        )
    published_events = fake_domain_event_publisher.last_published
    assert published_events.aggregate_type == group_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == test_group.id()
    assert isinstance(published_events.events[0], TemplateGroupDeleted)


@pytest.mark.group_service
def test_delete_default_group(
    test_group: Group,
    group_service: GroupService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_group_repository: FakeGroupRepository,
):
    tenant = uuid4().hex
    group = group_service.create_default_group(tenant)
    with pytest.raises(BaseTemplateException):
        group_service.delete_group(
            group_id=group.id(),
            tenant_id=tenant,
        )
