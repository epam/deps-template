from random import uniform
from uuid import uuid4

import pytest

from deps_template.domain.model import DataTypeCode, Template, Version

__all__ = [
    "full_version",
    "full_version2",
    "domain_version_name",
    "domain_blob_name_factory",
    "domain_field_code_factory",
    "domain_coordinates_factory",
    "stored_template",
    "version_without_markups",
    "stored_version",
]


def build_full_version(
    domain_blob_name_factory,
    domain_coordinates_factory,
    domain_field_code_factory,
    domain_version_name,
    stored_template,
):
    version = stored_template.create_version(domain_version_name)
    version.add_reference_pages([domain_blob_name_factory() for _ in range(6)])
    for page, _type in zip(version.reference_pages, DataTypeCode):
        version.save_markup(
            page,
            domain_field_code_factory(),
            _type,
            [domain_coordinates_factory() for _ in range(2)],
        )
    return version


@pytest.fixture
def domain_version_name():
    return uuid4().hex


@pytest.fixture
def domain_blob_name_factory():
    return lambda: uuid4().hex


@pytest.fixture
def domain_field_code_factory():
    return lambda: uuid4().hex


@pytest.fixture
def domain_coordinates_factory():
    return lambda: [uniform(0.0, 0.7), uniform(0.0, 0.7), uniform(0.0, 0.2), uniform(0.0, 0.2)]


@pytest.fixture
def stored_template(test_template, repositories):
    repositories.template().save(test_template)
    return test_template


@pytest.fixture
def full_version(
    stored_template: Template,
    domain_version_name,
    domain_blob_name_factory,
    domain_field_code_factory,
    domain_coordinates_factory,
) -> Version:
    return build_full_version(
        domain_blob_name_factory,
        domain_coordinates_factory,
        domain_field_code_factory,
        domain_version_name,
        stored_template,
    )


@pytest.fixture
def full_version2(
    stored_template: Template,
    domain_version_name,
    domain_blob_name_factory,
    domain_field_code_factory,
    domain_coordinates_factory,
) -> Version:
    return build_full_version(
        domain_blob_name_factory,
        domain_coordinates_factory,
        domain_field_code_factory,
        domain_version_name,
        stored_template,
    )


@pytest.fixture
def stored_version(full_version, repositories) -> Version:
    repositories.version().save(full_version)
    return full_version


@pytest.fixture
def version_without_markups(
    stored_template: Template,
    domain_version_name,
    domain_blob_name_factory,
) -> Version:
    version = stored_template.create_version(domain_version_name)
    version.add_reference_pages([domain_blob_name_factory() for _ in range(2)])

    return version
