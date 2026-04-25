import pytest

from deps_template.domain.model import DataTypeCode
from deps_template.infrastructure.services.markup_extraction.textract import (
    RelationshipDictKeys,
)
from deps_template.infrastructure.services.markup_extraction.textract.block import (
    Block,
    BlockType,
)


@pytest.mark.textract_automarkup
def test_block_is_key__true():
    key_block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [{"Type": "VALUE", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {},
    )

    assert key_block.is_key


@pytest.mark.textract_automarkup
def test_block_is_key__false():
    key_block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["VALUE"],
            "Relationships": [{"Type": "CHILD", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {},
    )

    assert not key_block.is_key


@pytest.mark.textract_automarkup
def test_block_no_children():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [{"Type": "VALUE", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {},
    )

    assert block.children == []


@pytest.mark.textract_automarkup
def test_block_with_children():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["VALUE"],
            "Relationships": [{"Type": "CHILD", "Ids": ["2", "3"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "2": {
                "BlockType": "WORD",
                "Text": "TEST",
                "Id": "2",
            },
            "3": {
                "BlockType": "WORD",
                "Text": "TEST3",
                "Id": "3",
            },
        },
    )

    children = block.children
    assert len(children) == 2
    assert [child.id for child in children] == block.relationships[0][RelationshipDictKeys.IDS]


@pytest.mark.textract_automarkup
def test_block_with_values():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [{"Type": "VALUE", "Ids": ["2", "3"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "2": {
                "BlockType": "KEY_VALUE_SET",
                "EntityTypes": ["VALUE"],
                "Relationships": [{"Type": "CHILD", "Ids": ["7", "8"]}],
                "Id": "2",
                "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
            },
            "3": {
                "BlockType": "KEY_VALUE_SET",
                "EntityTypes": ["VALUE"],
                "Relationships": [{"Type": "VALUE", "Ids": ["5", "6"]}],
                "Id": "3",
                "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
            },
        },
    )

    values = block.value_blocks
    assert len(values) == 2
    assert [value.id for value in values] == block.relationships[0][RelationshipDictKeys.IDS]


@pytest.mark.textract_automarkup
def test_block_values():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [{"Type": "CHILD", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {},
    )

    assert block.value_blocks == []


@pytest.mark.textract_automarkup
def test_block_coordinates():
    key_block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [{"Type": "VALUE", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {},
    )

    assert key_block.coordinates == [0.2, 0.1, 0.3, 0.4]


@pytest.mark.textract_automarkup
def test_block_text_concatenated_from_children():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["VALUE"],
            "Relationships": [{"Type": "CHILD", "Ids": ["2", "3", "4"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "2": {
                "BlockType": "WORD",
                "Text": "TEST",
                "Id": "2",
            },
            "3": {
                "BlockType": "WORD",
                "Text": "TEST3",
                "Id": "3",
            },
            "4": {
                "BlockType": "SELECTION_ELEMENT",
                "Id": "4",
            },
        },
    )

    text = " ".join(child.word for child in block.children if child.block_type == BlockType.WORD)
    assert block.text == text


@pytest.mark.textract_automarkup
def test_block_field_type_string():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["VALUE"],
            "Relationships": [{"Type": "CHILD", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "2": {
                "BlockType": "WORD",
                "Text": "TEST",
                "Id": "2",
            },
        },
    )

    assert block.field_type == DataTypeCode.STRING


@pytest.mark.textract_automarkup
def test_block_field_type_checkmark():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["VALUE"],
            "Relationships": [{"Type": "CHILD", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "2": {
                "BlockType": "SELECTION_ELEMENT",
                "Id": "2",
            },
        },
    )

    assert block.field_type == DataTypeCode.CHECKMARK


@pytest.mark.textract_automarkup
def test_block_markup_no_values():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [{"Type": "CHILD", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {},
    )

    assert block.markup == {}


@pytest.mark.textract_automarkup
def test_block_markup():
    block = Block(
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [
                {"Type": "CHILD", "Ids": ["2", "3"]},
                {"Type": "VALUE", "Ids": ["4"]},
            ],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "2": {
                "BlockType": "WORD",
                "Text": "HELLO",
                "Id": "2",
            },
            "3": {
                "BlockType": "WORD",
                "Text": "WORLD",
                "Id": "3",
            },
            "4": {
                "BlockType": "KEY_VALUE_SET",
                "EntityTypes": ["VALUE"],
                "Relationships": [{"Type": "CHILD", "Ids": ["5"]}],
                "Id": "4",
                "Geometry": {"BoundingBox": {"Top": 0.4, "Left": 0.3, "Width": 0.2, "Height": 0.5}},
            },
            "5": {
                "BlockType": "WORD",
                "Id": "5",
            },
        },
    )
    text = "HELLO WORLD"
    assert block.markup == {DataTypeCode.STRING: [(text, [0.3, 0.4, 0.2, 0.5])]}
