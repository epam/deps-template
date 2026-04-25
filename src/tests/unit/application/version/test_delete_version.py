from uuid import uuid4

import pytest

from deps_template.application import VersionService
from deps_template.domain.exceptions import TemplateNotFoundError, VersionNotFoundError
from deps_template.domain.model import Template, Version, VersionDeleted
from tests.fakes import FakeDomainEventPublisher, FakeVersionRepository


@pytest.mark.version_service
def test_delete_version(
    test_template: Template,
    test_version: Version,
    version_service: VersionService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_version_repository: FakeVersionRepository,
):
    version_service.delete_version(
        version_id=test_version.id(),
        template_id=test_version.template_id(),
        tenant_id=test_template.tenant_id(),
    )
    with pytest.raises(VersionNotFoundError):
        fake_version_repository.version_of_id(version_id=test_version.id(), template_id=test_version.template_id())

    published_events = fake_domain_event_publisher.last_published

    assert published_events.aggregate_type == version_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == test_version.id()
    assert isinstance(published_events.events[0], VersionDeleted)


@pytest.mark.version_service
def test_delete_version__wrong_tenant(
    test_version: Version,
    version_service: VersionService,
):
    with pytest.raises(TemplateNotFoundError):
        version_service.delete_version(
            version_id=test_version.id(),
            template_id=test_version.template_id(),
            tenant_id=uuid4().hex,
        )
