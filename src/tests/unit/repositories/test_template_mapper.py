from deps_template.infrastructure.repositories.template.mapper import TemplateMapper


def test_template_mapper__successful(test_template):
    template_dict = TemplateMapper.to_dict(test_template)
    res = TemplateMapper.from_dict(template_dict)

    assert res.engine == test_template.engine
    assert res.id() == test_template.id()
    assert res.language == test_template.language
    assert res.name == test_template.name
    assert res.tenant_id() == test_template.tenant_id()
