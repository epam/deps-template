from uuid import uuid4

import pytest

from deps_template.domain.model.version import *


def test_delete_reference_page_markups__ref_page_exists__markups_deleted(
    test_version_with_pages: Version,
):
    reference_page_1, reference_page_2, _ = list(rp for rp in test_version_with_pages.reference_pages.values())
    code, type_, coordinates = (
        uuid4().hex,
        DataTypeCode.STRING,
        [[0.5, 0.5, 0.5, 0.5]],
    )
    test_version_with_pages.save_markup(reference_page_1.id(), code, type_, coordinates)
    test_version_with_pages.save_markup(reference_page_2.id(), uuid4().hex, type_, coordinates)
    test_version_with_pages.delete_reference_page_markups(reference_page_1.id())

    assert test_version_with_pages.reference_pages[reference_page_1.id()].markups == {}
    assert len(test_version_with_pages.reference_pages[reference_page_2.id()].markups) == 1


def test_delete_reference_page_markups__ref_page_doesnt_exist__raise_error(
    test_version_with_pages: Version,
):
    with pytest.raises(RuntimeError):
        test_version_with_pages.delete_reference_page_markups("fake_ref_id")
