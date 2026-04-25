import json
from uuid import uuid4

import pytest

from deps_template.domain.model import *
from deps_template.infrastructure.access_management import user
from deps_template.infrastructure.services.proxies import OCRProxy
from tests.fakes import (
    FakeDomainEventPublisher,
    FakeFileStorage,
    FakeGroupRepository,
    FakeTemplateRepository,
    FakeTextractClient,
    FakeUnifierProxy,
    FakeVersionRepository,
    FakeVersionViewRepository,
)


@pytest.fixture
def template_service(application):
    with application.reset_singletons():
        yield application.template()


@pytest.fixture
def markup_extraction_service(application):
    with application.reset_singletons():
        yield application.markup_extraction()


@pytest.fixture
def version_service(application):
    return application.version()


@pytest.fixture
def auto_markup_service(application):
    return application.auto_markup()


@pytest.fixture
def group_service(application):
    return application.group()


@pytest.fixture(autouse=True, scope="session")
def fake_domain_event_publisher(containers):
    with containers.domain_event_publisher.override(FakeDomainEventPublisher()) as dep:
        yield dep()
        del dep().last_published


@pytest.fixture(autouse=True)
def fake_command_producer(containers, mocker):
    mock = mocker.Mock(containers.command_producer())
    with containers.command_producer.override(mock) as cp:
        yield cp()


@pytest.fixture(scope="session", autouse=True)
def fake_template_repository(containers):
    with containers.repositories.template.override(FakeTemplateRepository()):
        yield containers.repositories.template()


@pytest.fixture(autouse=True, scope="session")
def fake_group_repository(containers):
    with containers.repositories.group.override(FakeGroupRepository()):
        yield containers.repositories.group()


@pytest.fixture(autouse=True, scope="session")
def fake_textract_client(containers):
    with containers.external_services.textract.override(FakeTextractClient()):
        yield containers.external_services.textract()


@pytest.fixture(scope="session")
def fake_version_repository(containers):
    with containers.repositories.version.override(FakeVersionRepository()):
        yield containers.repositories.version()


@pytest.fixture(scope="session")
def fake_version_view_repository(containers, fake_version_repository):
    fake_version_view_repo = FakeVersionViewRepository(fake_version_repository._db)
    with containers.repositories.version_view.override(fake_version_view_repo):
        yield containers.repositories.version_view()


@pytest.fixture(scope="session", autouse=True)
def fake_file_storage(containers):
    with containers.external_services.file_storage_proxy.override(FakeFileStorage()):
        yield containers.external_services.file_storage_proxy()


@pytest.fixture
def fake_unifier_proxy():
    return FakeUnifierProxy()


@pytest.fixture
def postgres_datasource_mock(mocker, containers):
    mock = mocker.Mock(containers.datasources.postgres_datasource())
    with containers.datasources.postgres_datasource.override(mock) as postgres_datasource:
        yield postgres_datasource()


@pytest.fixture
def test_template(this_user):
    return TemplateFactory.make(this_user["organisation"], uuid4().hex, uuid4().hex, uuid4().hex)


@pytest.fixture
def test_group(this_user):
    return GroupFactory.make(this_user["organisation"], uuid4().hex, order=2, is_default=False)


@pytest.fixture
def test_version(test_template):
    return test_template.create_version(uuid4().hex)


@pytest.fixture
def test_version_with_page(test_template):
    version = test_template.create_version(uuid4().hex)
    version.add_reference_pages([uuid4().hex])
    version.commands.clear()
    return version


@pytest.fixture
def test_version_with_pages(test_template):
    version = test_template.create_version(uuid4().hex)
    version.add_reference_pages([uuid4().hex, uuid4().hex, uuid4().hex])
    version.commands.clear()
    return version


@pytest.fixture
def ocr_proxy_mock(mocker):
    proxy = OCRProxy("http://localhost:5010")

    with open("tests/files/ocred_image.json") as f:
        ocr_response = json.load(f)

    mock_request = mocker.Mock()
    mock_request.return_value.status_code = 200
    mock_request.return_value.json.return_value = ocr_response
    proxy._session.post = mock_request

    yield proxy


@pytest.fixture(autouse=True)
def extraction_proxy_mock(containers, mocker):
    with containers.external_services.extraction_proxy.override(
        mocker.Mock(containers.external_services.extraction_proxy.cls)
    ) as proxy:
        yield proxy()


@pytest.fixture
def add_default_group(group_service):
    group_service.create_default_group(user.get()["organisation"])


@pytest.fixture
def template_matcher(application):
    return application.template_matcher()
