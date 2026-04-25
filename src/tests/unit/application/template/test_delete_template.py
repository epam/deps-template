from uuid import uuid4

import pytest

from deps_template.application import TemplateService
from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.model import Template, TemplateDeleted
from tests.fakes import FakeDomainEventPublisher, FakeTemplateRepository


@pytest.mark.template_service
def test_delete_template(
    test_template: Template,
    template_service: TemplateService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_template_repository: FakeTemplateRepository,
):
    template_service.delete_template(
        template_id=test_template.id(),
        tenant_id=test_template.tenant_id(),
    )
    _check_template_deleted(fake_domain_event_publisher, fake_template_repository, template_service, test_template)


@pytest.mark.template_service
def test_delete_templates(
    test_template: Template,
    template_service: TemplateService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_template_repository: FakeTemplateRepository,
):
    template_service.delete_templates(
        [test_template.id()],
        tenant_id=test_template.tenant_id(),
    )

    _check_template_deleted(fake_domain_event_publisher, fake_template_repository, template_service, test_template)


def _check_template_deleted(fake_domain_event_publisher, fake_template_repository, template_service, test_template):
    with pytest.raises(TemplateNotFoundError):
        fake_template_repository.template_of_id(
            template_id=test_template.id(),
            tenant_id=test_template.tenant_id(),
        )
    published_events = fake_domain_event_publisher.last_published
    assert published_events.aggregate_type == template_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == test_template.id()
    assert isinstance(published_events.events[0], TemplateDeleted)
