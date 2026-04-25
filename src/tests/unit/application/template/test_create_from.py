import datetime as dt
from uuid import uuid4

import pytest

from deps_template.application import GroupService, TemplateService
from deps_template.domain.model import ExtractorFieldsDuplicated, TemplateCreated
from tests.fakes import FakeDomainEventPublisher, FakeTemplateRepository


@pytest.mark.template_service
def test_create_from(
    template_service: TemplateService,
    group_service: GroupService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_template_repository: FakeTemplateRepository,
):
    name, language, engine, tenant_id, description = (
        uuid4().hex,
        uuid4().hex,
        uuid4().hex,
        uuid4().hex,
        uuid4().hex,
    )

    group = group_service.create_default_group(tenant_id)
    src_template = template_service.create_template(name, language, engine, tenant_id)
    copied_template = template_service.create_from(
        src_template.id(),
        name=uuid4().hex,
        language=uuid4().hex,
        engine=uuid4().hex,
        tenant_id=tenant_id,
        description=description,
    )

    stored_template = fake_template_repository.template_of_id(copied_template.id(), tenant_id)

    assert copied_template == stored_template
    assert isinstance(copied_template.created_at, dt.datetime)
    assert copied_template.description == stored_template.description
    assert copied_template.group_id == group.id

    published_events = fake_domain_event_publisher.last_published

    assert published_events.aggregate_type == template_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == copied_template.id()
    assert len(published_events.events) == 2
    assert isinstance(published_events.events[0], TemplateCreated)
    assert isinstance(published_events.events[1], ExtractorFieldsDuplicated)


@pytest.mark.template_service
def test_create_template_from__template_added_to_specified_group(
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
    copied_template = template_service.create_from(
        template.id(),
        name=uuid4().hex,
        language=uuid4().hex,
        engine=uuid4().hex,
        tenant_id=tenant_id,
        group_id=group.id(),
    )

    assert copied_template.group_id == group.id
