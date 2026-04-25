from uuid import uuid4

import pytest

from deps_template.domain.model.events import TemplateCreated
from deps_template.domain.model.template import *


@pytest.mark.template
def test_template_factory():
    tenant_id, name, language, engine = (
        uuid4().hex,
        uuid4().hex,
        uuid4().hex,
        uuid4().hex,
    )
    template = TemplateFactory.make(tenant_id, name, language, engine)

    assert name == template.name
    assert language == template.language
    assert engine == template.engine
    assert 1 == len(template.events)

    event = template.events[0]

    assert isinstance(event, TemplateCreated)
    assert event.template_id == template.id()
    assert event.tenant_id == template.tenant_id()
    assert event.name == template.name
    assert event.language == template.language
    assert event.engine == template.engine
