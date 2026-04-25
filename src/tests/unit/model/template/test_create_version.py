from uuid import uuid4

import pytest

from deps_template.domain.model.events import VersionCreated
from deps_template.domain.model.template import *
from deps_template.domain.model.version import *


@pytest.mark.template
def test_create_version(test_template: Template):
    name = uuid4().hex

    version = test_template.create_version(name)

    assert test_template.id == version.template_id
    assert name == version.name
    assert 1 == len(version.events)

    event = version.events[0]

    assert isinstance(event, VersionCreated)
    assert event.version_id == version.id()
    assert event.template_id == version.template_id()
