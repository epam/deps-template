import pytest


@pytest.fixture(autouse=True, scope="function")
def set_fake_template_repository(template_service, fake_template_repository):
    original_repository = template_service._template_repository
    template_service._template_repository = fake_template_repository
    yield
    template_service._template_repository = original_repository


@pytest.fixture(autouse=True, scope="function")
def add_template(test_template, fake_template_repository):
    test_template.events.clear()
    fake_template_repository.save(test_template)
