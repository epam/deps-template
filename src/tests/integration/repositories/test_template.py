from uuid import uuid4

import pytest

from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.model import TemplateDeleted, TenantId


class TestTemplateRepository:
    def test_template_of_id__template_not_exists__not_found_error(self, template_repository, test_template):
        with pytest.raises(TemplateNotFoundError):
            template_repository.template_of_id(test_template.id(), test_template.tenant_id())

    def test_templates_of_ids__template_exists__templates(self, template_repository, test_template, template_factory):
        templates = template_factory.build_batch(5, tenant_id=test_template.tenant_id)
        template_repository.save_all(templates)
        assert len(template_repository.all_templates_of_tenant(test_template.tenant_id())) == 5
        fetched = sorted(
            template_repository.templates_of_ids({template.id() for template in templates}, test_template.tenant_id()),
            key=lambda x: x.id(),
        )
        expected = sorted(templates, key=lambda x: x.id())
        for fetched_template, expected_template in zip(fetched, expected):
            self._check_templates_for_equality(fetched_template, expected_template)

    def test_templates_of_ids__templates_dont_exists__not_found(self, template_repository, test_template):
        with pytest.raises(TemplateNotFoundError):
            template_repository.templates_of_ids({test_template.id()}, test_template.tenant_id())

    def test_templates_of_ids__some_templates_not_found__not_found(
        self, template_repository, test_template, template_factory
    ):
        templates = template_factory.build_batch(5, tenant_id=test_template.tenant_id)
        template_repository.save_all(templates[:4])
        assert len(template_repository.all_templates_of_tenant(test_template.tenant_id())) == 4
        with pytest.raises(TemplateNotFoundError):
            template_repository.templates_of_ids({template.id() for template in templates}, test_template.tenant_id())
        fetched = sorted(
            template_repository.templates_of_ids(
                {template.id() for template in templates[:4]}, test_template.tenant_id()
            ),
            key=lambda x: x.id(),
        )
        expected = sorted(templates[:4], key=lambda x: x.id())
        for fetched_template, expected_template in zip(fetched, expected):
            self._check_templates_for_equality(fetched_template, expected_template)

    def test_save__template_not_exists__stored(self, template_repository, test_template):
        template_repository.save(test_template)

        res = template_repository.template_of_id(test_template.id(), test_template.tenant_id())

        self._check_templates_for_equality(res, test_template)

    def test_save__template_exists__updated(
        self,
        template_repository,
        test_template,
        template_factory,
    ):
        new_template = template_factory(id_=test_template.id, tenant_id=test_template.tenant_id)
        template_repository.save(test_template)
        template_repository.save(new_template)

        res = template_repository.template_of_id(test_template.id(), test_template.tenant_id())

        self._check_templates_for_equality(res, new_template)

    def test_all_templates_of_tenant__templates_not_exist__empty_list(self, template_repository, test_template):
        res = template_repository.all_templates_of_tenant(test_template.tenant_id())

        assert res == []

    def test_all_templates_of_tenant__filter_by_group_id(
        self, template_repository, template_factory, group_repository, test_group
    ):
        group_repository.save(test_group)

        tenant_id = uuid4().hex

        no_group_templates = template_factory.build_batch(3, tenant_id=TenantId(tenant_id))
        template_repository.save_all(no_group_templates)

        group_templates = template_factory.build_batch(3, tenant_id=TenantId(tenant_id), group_id=test_group.id)
        template_repository.save_all(group_templates)

        saved_group_templates = template_repository.all_templates_of_tenant(tenant_id, group_id=test_group.id())
        assert len(saved_group_templates) == len(group_templates)
        self._check_template_batches_for_equality(saved_group_templates, group_templates)

        saved_no_group_templates = template_repository.all_templates_of_tenant(tenant_id, group_id=None)
        assert len(saved_no_group_templates) == len(no_group_templates)
        self._check_template_batches_for_equality(saved_no_group_templates, no_group_templates)

        all_templates = template_repository.all_templates_of_tenant(tenant_id)
        assert len(all_templates) == len(group_templates) + len(no_group_templates)

    def test_save_all__templates_not_exist__stored(self, template_repository, test_template, template_factory):
        template1 = template_factory(tenant_id=test_template.tenant_id)
        template2 = template_factory(tenant_id=test_template.tenant_id)
        template_list = [test_template, template1, template2]
        template_repository.save_all(template_list)

        res = template_repository.all_templates_of_tenant(test_template.tenant_id())

        self._check_template_batches_for_equality(res, template_list)

    def test_save_all__templates_exist__updated(self, template_repository, test_template, template_factory):
        template1 = template_factory(tenant_id=test_template.tenant_id)
        template2 = template_factory(tenant_id=test_template.tenant_id)
        template_list = [test_template, template1, template2]
        template_repository.save_all(template_list)

        assert template_repository.all_templates_of_tenant(test_template.tenant_id())

        changed_template1 = template_factory(id_=test_template.id, tenant_id=test_template.tenant_id)
        changed_template2 = template_factory(id_=template1.id, tenant_id=test_template.tenant_id)
        changed_template3 = template_factory(id_=template2.id, tenant_id=test_template.tenant_id)
        changed_template_list = [changed_template1, changed_template2, changed_template3]
        template_repository.save_all(changed_template_list)

        res = template_repository.all_templates_of_tenant(test_template.tenant_id())

        self._check_template_batches_for_equality(res, changed_template_list)

    def test_save_all__empty_list__no_error(self, template_repository):
        template_repository.save_all([])

    def test_delete__template_exists__deleted(self, template_repository, test_template):
        template_repository.save(test_template)
        assert template_repository.template_of_id(test_template.id(), test_template.tenant_id())

        template_repository.delete(test_template)

        with pytest.raises(TemplateNotFoundError):
            template_repository.template_of_id(test_template.id(), test_template.tenant_id())
        assert isinstance(test_template.events[1], TemplateDeleted)

    def test_delete_all__templates_exist__deleted(self, template_repository, test_template, template_factory):
        template1 = template_factory(tenant_id=test_template.tenant_id)
        template2 = template_factory(tenant_id=test_template.tenant_id)
        template_list = [test_template, template1, template2]
        template_repository.save_all(template_list)
        assert len(template_repository.all_templates_of_tenant(test_template.tenant_id())) == 3

        template_repository.delete_all(template_list)

        assert template_repository.all_templates_of_tenant(test_template.tenant_id()) == []
        for template in template_list:
            assert isinstance(template.events[1], TemplateDeleted)

    def test_delete_all__empty_list__no_error(self, template_repository):
        template_repository.delete_all([])

    def test_has_template__template_exists__true(self, template_repository, test_template):
        template_repository.save(test_template)

        res = template_repository.has_template(test_template.id(), test_template.tenant_id())

        assert res is True

    def test_has_template__template_not_exists__false(self, template_repository, test_template):
        res = template_repository.has_template(test_template.id(), test_template.tenant_id())

        assert res is False

    @staticmethod
    def _check_templates_for_equality(template1, template2):
        assert template1.engine == template2.engine
        assert template1.id() == template2.id()
        assert template1.language == template2.language
        assert template1.name == template2.name
        assert template1.tenant_id() == template2.tenant_id()
        assert template1.created_at == template2.created_at
        assert template1.description == template2.description

    def _check_template_batches_for_equality(self, template_batch1, template_batch2):
        for template1, template2 in zip(
            sorted(template_batch1, key=lambda x: x.id()),
            sorted(template_batch2, key=lambda x: x.id()),
        ):
            self._check_templates_for_equality(template1, template2)
