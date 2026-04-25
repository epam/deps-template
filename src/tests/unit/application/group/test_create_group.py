from uuid import uuid4

import pytest

from deps_template import constants
from deps_template.application import GroupService
from deps_template.domain.model import DefaultTemplateGroupCreated, TemplateGroupCreated
from tests.fakes import FakeDomainEventPublisher, FakeGroupRepository


@pytest.mark.group_service
def test_create_group(
    group_service: GroupService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_group_repository: FakeGroupRepository,
):
    name, tenant_id = uuid4().hex, uuid4().hex

    group = group_service.create_group(name, tenant_id)

    assert name == group.name
    assert tenant_id == group.tenant_id()
    assert 1 == len(group.events)

    stored_group = fake_group_repository.group_of_id(group_id=group.id(), tenant_id=tenant_id)

    assert group.id() == stored_group.id()
    assert group.name == stored_group.name
    assert isinstance(stored_group.order, int)

    published_events = fake_domain_event_publisher.last_published

    assert published_events.aggregate_type == group_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == group.id()
    assert isinstance(published_events.events[0], TemplateGroupCreated)


@pytest.mark.group_service
def test_create_default_group(
    group_service: GroupService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_group_repository: FakeGroupRepository,
):
    tenant_id = uuid4().hex

    group = group_service.create_default_group(tenant_id)

    assert group.name == constants.DEFAULT_GROUP_NAME
    assert group.tenant_id() == tenant_id
    assert group.is_default
    assert 2 == len(group.events)

    stored_group = fake_group_repository.group_of_id(group_id=group.id(), tenant_id=tenant_id)

    assert group.id() == stored_group.id()
    assert group.is_default == stored_group.is_default
    assert isinstance(stored_group.order, int)

    published_events = fake_domain_event_publisher.last_published

    assert published_events.aggregate_type == group_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == group.id()
    assert isinstance(published_events.events[0], TemplateGroupCreated)
    assert isinstance(published_events.events[1], DefaultTemplateGroupCreated)
