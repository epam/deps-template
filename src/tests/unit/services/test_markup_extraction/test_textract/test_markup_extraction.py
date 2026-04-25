from unittest import mock

import pytest

from deps_template.domain.model import DataTypeCode
from deps_template.infrastructure.services.markup_extraction import (
    TextractMarkupExtraction,
)
from deps_template.infrastructure.services.markup_extraction.textract.block import (
    BlockFactory,
)
from tests.data.textract_samples import (
    KEY_WITH_SEVERAL_CHILD_BLOCKS,
    ONLY_CHECKMARK_BLOCKS,
    ONLY_STRING_BLOCKS,
    VALUE_WITH_SEVERAL_CHILD_BLOCKS,
)
from tests.fakes import FakeTextractClient


@pytest.mark.automarkup
def test_markup_extraction(monkeypatch):
    textract = FakeTextractClient()
    monkeypatch.setattr(
        textract,
        "get_analyze_document_response",
        mock.Mock(
            side_effect=[
                ONLY_STRING_BLOCKS + VALUE_WITH_SEVERAL_CHILD_BLOCKS,
                ONLY_CHECKMARK_BLOCKS + KEY_WITH_SEVERAL_CHILD_BLOCKS,
            ]
        ),
    )

    me = TextractMarkupExtraction(
        textract=textract,
        file_storage=mock.Mock(),
    )

    expected = {
        "image.png": {
            DataTypeCode.STRING: [
                ("AGENCY", [0.3, 0.4, 0.2, 0.5]),
                ("HELLO", [0.6, 0.2, 0.4, 0.3]),
                ("COOL", [0.4, 0.7, 0.2, 0.2]),
            ],
            DataTypeCode.CHECKMARK: [
                ("key", [0.3, 0.4, 0.2, 0.5]),
            ],
        },
        "document.jpeg": {
            DataTypeCode.STRING: [
                ("key-part-1 key-part-2 key-part-3", [0.3, 0.4, 0.2, 0.5]),
            ],
            DataTypeCode.CHECKMARK: [
                ("CHECKMARK_KEY", [0.6, 0.5, 0.3, 0.2]),
                ("CHECKMARK_KEY_2", [0.3, 0.4, 0.5, 0.4]),
                ("CHECKMARK_KEY_3", [0.1, 0.2, 0.6, 0.7]),
            ],
        },
    }

    result = me.extract_markups(["image.png", "document.jpeg"])

    assert result == expected


@pytest.mark.automarkup
def test_markup_extraction_only_string_blocks():
    expected_result = {
        DataTypeCode.STRING: [
            ("AGENCY", [0.3, 0.4, 0.2, 0.5]),
            ("HELLO", [0.6, 0.2, 0.4, 0.3]),
            ("COOL", [0.4, 0.7, 0.2, 0.2]),
        ],
    }

    markup = TextractMarkupExtraction(None, None)._convert_blocks(BlockFactory.make(ONLY_STRING_BLOCKS))

    assert markup == expected_result


@pytest.mark.automarkup
def test_markup_extraction_only_checkmark_blocks():
    expected_result = {
        DataTypeCode.CHECKMARK: [
            ("CHECKMARK_KEY", [0.6, 0.5, 0.3, 0.2]),
            ("CHECKMARK_KEY_2", [0.3, 0.4, 0.5, 0.4]),
            ("CHECKMARK_KEY_3", [0.1, 0.2, 0.6, 0.7]),
        ],
    }

    markup = TextractMarkupExtraction(None, None)._convert_blocks(BlockFactory.make(ONLY_CHECKMARK_BLOCKS))

    assert markup == expected_result


@pytest.mark.automarkup
def test_markup_extraction_key_with_several_child_blocks():
    expected_result = {
        DataTypeCode.STRING: [
            ("key-part-1 key-part-2 key-part-3", [0.3, 0.4, 0.2, 0.5]),
        ],
    }

    markup = TextractMarkupExtraction(None, None)._convert_blocks(BlockFactory.make(KEY_WITH_SEVERAL_CHILD_BLOCKS))

    assert markup == expected_result


@pytest.mark.automarkup
def test_markup_extraction_value_with_several_child_blocks():
    expected_result = {
        DataTypeCode.CHECKMARK: [
            ("key", [0.3, 0.4, 0.2, 0.5]),
        ],
    }

    markup = TextractMarkupExtraction(None, None)._convert_blocks(BlockFactory.make(VALUE_WITH_SEVERAL_CHILD_BLOCKS))

    assert markup == expected_result
