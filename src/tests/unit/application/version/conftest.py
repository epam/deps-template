import pytest


@pytest.fixture(autouse=True, scope="function")
def set_fake_template_repository(version_service, fake_template_repository):
    original_repository = version_service._template_repository
    version_service._template_repository = fake_template_repository
    yield
    version_service._template_repository = original_repository


@pytest.fixture(autouse=True, scope="function")
def set_fake_version_repository(version_service, fake_version_repository):
    original_repository = version_service._version_repository
    version_service._version_repository = fake_version_repository
    yield
    version_service._version_repository = original_repository


@pytest.fixture(autouse=True, scope="function")
def add_template(test_template, fake_template_repository):
    test_template.events.clear()
    fake_template_repository.save(test_template)


@pytest.fixture(autouse=True, scope="function")
def add_version(test_version, test_version_with_page, fake_version_repository):
    test_version.events.clear()
    test_version_with_page.events.clear()
    fake_version_repository.save(test_version)
    fake_version_repository.save(test_version_with_page)
