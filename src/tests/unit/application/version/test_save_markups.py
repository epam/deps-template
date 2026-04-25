from uuid import uuid4

import pytest

from deps_template.application import VersionService
from deps_template.domain.model import (
    Coordinate,
    DataTypeCode,
    Markup,
    Template,
    Version,
)


@pytest.mark.version_service
def test_save_markups(
    test_template: Template,
    test_version_with_page: Version,
    version_service: VersionService,
):
    reference_page = next(rp for rp in test_version_with_page.reference_pages.values())
    test_field_id = uuid4().hex
    coordinates = [[0.5, 0.5, 0.5, 0.5]]
    markup_type = DataTypeCode.STRING

    version_service.save_markups(
        version_id=test_version_with_page.id(),
        template_id=test_version_with_page.template_id(),
        tenant_id=test_template.tenant_id(),
        reference_page_id=reference_page.id(),
        markups={test_field_id: coordinates},
        markup_types={test_field_id: markup_type},
    )

    assert 1 == len(reference_page.markups.values())

    markup = next(markup for markup in reference_page.markups.values())

    assert isinstance(markup, Markup)
    assert test_field_id == markup.code
    assert markup_type == markup.type
    assert [Coordinate(*coordinate) for coordinate in coordinates] == markup.coordinates
