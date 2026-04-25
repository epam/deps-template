from uuid import uuid4

import pytest

from deps_template.application import AutoMarkupService
from deps_template.domain.exceptions import TemplateNotFoundError, VersionNotFoundError
from deps_template.domain.interfaces.repositories import ITemplateRepository
from deps_template.domain.model import Template


@pytest.mark.auto_markup_service
def test_implement_auto_markup_template_not_exists__error(
    auto_markup_service: AutoMarkupService,
    test_template: Template,
):
    with pytest.raises(TemplateNotFoundError):
        auto_markup_service.implement_auto_markup(
            version_id=str(uuid4()),
            template_id=test_template.id(),
            tenant_id=test_template.tenant_id(),
        )


@pytest.mark.auto_markup_service
def test_implement_auto_markup_for_template_version_not_exists__error(
    auto_markup_service: AutoMarkupService,
    test_template: Template,
    fake_template_repository: ITemplateRepository,
):
    fake_template_repository.save(test_template)

    with pytest.raises(VersionNotFoundError):
        auto_markup_service.implement_auto_markup(
            version_id=str(uuid4()),
            template_id=test_template.id(),
            tenant_id=test_template.tenant_id(),
        )
