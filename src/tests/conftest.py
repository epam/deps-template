from uuid import uuid4

import pytest
from fastapi import FastAPI
from pytest_factoryboy import register
from starlette.testclient import TestClient

from deps_template.api import auth
from deps_template.constants import TemplateMatcher
from deps_template.domain.model import GroupFactory as DomainGroupFactory
from deps_template.domain.model import TemplateFactory as DomainTemplateFactory
from deps_template.entrypoint import create_fastapi
from deps_template.infrastructure.access_management.context_vars import user
from tests.factories import (
    CoordinateFactory,
    GroupFactory,
    MarkupFactory,
    ReferencePageFactory,
    TemplateFactory,
    VersionFactory,
)

from .version_fixtures import *


@pytest.fixture(scope="session")
def app() -> FastAPI:
    fastapi_app = create_fastapi()

    yield fastapi_app


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="session")
def containers(app):
    return app.containers


@pytest.fixture
def reset_singletons(containers):
    containers.reset_singletons()


@pytest.fixture
def repositories(containers):
    return containers.repositories


@pytest.fixture
def application(containers):
    return containers.application


@pytest.fixture
def this_user(test_tenant_id):
    return dict(
        subject="Tiger",
        groups=[test_tenant_id],
        token="token",
        roles=[],
        organisation=test_tenant_id,
    )


@pytest.fixture(autouse=True)
def set_this_user(this_user):
    user.set(this_user)


@pytest.fixture
def test_tenant_id():
    return uuid4().hex


@pytest.fixture
def test_template_name():
    return uuid4().hex


@pytest.fixture
def test_template_language():
    return uuid4().hex


@pytest.fixture
def test_template_engine():
    return uuid4().hex


@pytest.fixture
def test_template(this_user, test_template_name, test_template_language, test_template_engine):
    return DomainTemplateFactory.make(
        tenant_id=this_user["organisation"],
        name=test_template_name,
        language=test_template_language,
        engine=test_template_engine,
    )


@pytest.fixture
def test_group(this_user):
    return DomainGroupFactory.make(this_user["organisation"], uuid4().hex, order=2, is_default=False)


@pytest.fixture
def enable_ordering_template_matcher(reset_singletons, application):
    with application.config.template_matcher.override(TemplateMatcher.ORDERING_MATCHER):
        yield


@pytest.fixture(autouse=True)
def mocked_middleware(monkeypatch, mocker):
    monkeypatch.setattr(auth, "set_user_from_jwt", mocker.Mock({}))


register(TemplateFactory)
register(CoordinateFactory)
register(MarkupFactory)
register(ReferencePageFactory)
register(VersionFactory)
register(GroupFactory)
