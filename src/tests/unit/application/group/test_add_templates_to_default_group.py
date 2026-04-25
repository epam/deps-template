from uuid import uuid4

import pytest

from deps_template.application import GroupService
from deps_template.domain.model import TenantId
from tests.fakes import FakeTemplateRepository


@pytest.mark.group_service
def test_add_templates_to_default_group(
    group_service: GroupService,
    fake_template_repository: FakeTemplateRepository,
    template_factory,
):
    tenant_id = uuid4().hex
    fake_template_repository.save_all(template_factory.build_batch(3, tenant_id=TenantId(tenant_id)))

    group = group_service.create_default_group(tenant_id)

    group_service.add_templates_to_default_group(group.tenant_id())

    templates = fake_template_repository.all_templates_of_tenant(tenant_id)

    assert all(template.group_id() == group.id() for template in templates)
