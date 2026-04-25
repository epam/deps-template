from uuid import uuid4

import pytest

from deps_template.application import VersionService
from deps_template.domain.model import Template, VersionCreated
from tests.fakes import FakeDomainEventPublisher, FakeVersionRepository


@pytest.mark.version_service
def test_create_version(
    test_template: Template,
    version_service: VersionService,
    fake_domain_event_publisher: FakeDomainEventPublisher,
    fake_version_repository: FakeVersionRepository,
):
    name, original_blob_name, preprocessed_blob_name, description = uuid4().hex, uuid4().hex, uuid4().hex, uuid4().hex

    version = version_service.create_version(
        template_id=test_template.id(),
        tenant_id=test_template.tenant_id(),
        name=name,
        original_blob_names=[original_blob_name],
        preprocessed_blob_names=[preprocessed_blob_name],
        description=description,
    )

    assert test_template.id == version.template_id
    assert name == version.name
    assert 1 == len(version.reference_pages.values())
    assert 1 == next(rp.order for rp in version.reference_pages.values())
    assert preprocessed_blob_name == next(rp.blob_name for rp in version.reference_pages.values())
    assert version.description == description

    stored_version = fake_version_repository.version_of_id(
        version_id=version.id(),
        template_id=version.template_id(),
    )

    assert stored_version == version

    published_events = fake_domain_event_publisher.last_published

    assert published_events.aggregate_type == version_service.AGGREGATE_TYPE
    assert published_events.aggregate_id == version.id()
    assert isinstance(published_events.events[0], VersionCreated)
