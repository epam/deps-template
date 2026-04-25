import pytest

from deps_template.domain.model import Template, TemplateDeleted


@pytest.mark.template
def test_delete_template(test_template: Template):
    test_template.events.clear()
    test_template.delete()

    assert 1 == len(test_template.events)

    event = test_template.events[0]

    assert isinstance(event, TemplateDeleted)
    assert test_template.tenant_id() == event.tenant_id
    assert test_template.id() == event.template_id
