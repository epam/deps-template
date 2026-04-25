from uuid import uuid4

import pytest

from deps_template.domain.model.version import *


@pytest.mark.version
def test_add_reference_pages(test_version: Version):
    blob_name = uuid4().hex

    test_version.add_reference_pages([blob_name])

    assert 1 == len(test_version.reference_pages.values())

    reference_page = list(test_version.reference_pages.values())[0]

    assert blob_name == reference_page.blob_name
    assert 1 == reference_page.order
