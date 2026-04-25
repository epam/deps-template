from uuid import uuid4

import pytest

from deps_template.domain.model import Coordinate, DataTypeCode, Markup, Version


@pytest.mark.version
def test_save_markup(test_version_with_page: Version):
    reference_page = next(rp for rp in test_version_with_page.reference_pages.values())
    code, type_, coordinates = (
        uuid4().hex,
        DataTypeCode.STRING,
        [[0.5, 0.5, 0.5, 0.5]],
    )

    test_version_with_page.save_markup(reference_page.id(), code, type_, coordinates)

    assert 1 == len(reference_page.markups.values())

    markup = next(markup for markup in reference_page.markups.values())

    assert isinstance(markup, Markup)
    assert code == markup.code
    assert type_ == markup.type
    assert [Coordinate(*coordinate) for coordinate in coordinates] == markup.coordinates


def test_add_markup__markup_already_added_to_other_page(
    test_version_with_pages: Version,
):
    reference_page_1, reference_page_2, _ = list(rp for rp in test_version_with_pages.reference_pages.values())
    code, type_, coordinates = (
        uuid4().hex,
        DataTypeCode.STRING,
        [[0.5, 0.5, 0.5, 0.5]],
    )

    test_version_with_pages.save_markup(reference_page_1.id(), code, type_, coordinates)

    assert code in reference_page_1.markups
    assert code in test_version_with_pages._mark_out_fields
    assert reference_page_1.id() == test_version_with_pages._mark_out_fields[code]

    test_version_with_pages.save_markup(reference_page_2.id(), code, type_, coordinates)

    assert code not in reference_page_1.markups
    assert code in reference_page_2.markups
    assert reference_page_2.id() == test_version_with_pages._mark_out_fields[code]
