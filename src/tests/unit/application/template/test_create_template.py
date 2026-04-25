import datetime as dt
from uuid import uuid4

import pytest

from deps_template.application import GroupService, TemplateService
from deps_template.domain.model import TemplateCreated
from tests.fakes import FakeDomainEventPublisher, FakeTemplateRepository


@pytest.mark.template_service
def test_create_template(
    template_service: TemplateService,
    group_service: GroupService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_template_repository: FakeTemplateRepository,
):
    name, language, engine, tenant_id, description = (uuid4().hex, uuid4().hex, uuid4().hex, uuid4().hex, uuid4().hex)
    group = group_service.create_default_group(tenant_id)
    template = template_service.create_template(name, language, engine, tenant_id, description=description)

    assert name == template.name
    assert language == template.language
    assert engine == template.engine
    assert tenant_id == template.tenant_id()
    assert 1 == len(template.events)
    assert template.group_id == group.id
    assert isinstance(template.created_at, dt.datetime)
    assert template.description == description

    stored_template = fake_template_repository.template_of_id(template_id=template.id(), tenant_id=tenant_id)

    assert template == stored_template

    published_events = fake_domain_event_publisher.last_published

    assert published_events.aggregate_type == template_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == template.id()
    assert isinstance(published_events.events[0], TemplateCreated)


@pytest.mark.template_service
def test_create_template__template_added_to_specified_group(
    template_service: TemplateService,
    group_service: GroupService,
):
    name, language, engine, tenant_id = (
        uuid4().hex,
        uuid4().hex,
        uuid4().hex,
        uuid4().hex,
    )
    group = group_service.create_group(
        name=uuid4().hex,
        tenant_id=tenant_id,
    )

    template = template_service.create_template(name, language, engine, tenant_id, group_id=group.id())

    assert template.group_id == group.id
