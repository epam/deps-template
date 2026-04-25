# type: ignore
from collections import defaultdict

from deps_template.domain.model import Coordinates, DataTypeCode

from ..textract_client import (
    BlockDict,
    BlockDictKeys,
    RelationshipDict,
    RelationshipDictKeys,
)
from .block_type import BlockType
from .entity_type import EntityType
from .relation_type import RelationType

__all__ = ["Block"]


class Block:
    def __init__(self, block: BlockDict, block_map: dict[str, BlockDict]) -> None:
        self._block = block
        self._block_map = block_map

    @property
    def id(self) -> str:
        return self._block[BlockDictKeys.ID]

    @property
    def word(self) -> str:
        return self._block.get(BlockDictKeys.TEXT, "")

    @property
    def block_type(self) -> str:
        return self._block[BlockDictKeys.BLOCK_TYPE]

    @property
    def entity_types(self) -> list[str]:
        return self._block.get(BlockDictKeys.ENTITY_TYPES, [])

    @property
    def relationships(self) -> list[RelationshipDict]:
        return self._block.get(BlockDictKeys.RELATIONSHIPS, [])

    @property
    def is_key(self) -> bool:
        return self.block_type == BlockType.KEY_VALUE_SET and EntityType.KEY in self.entity_types

    @property
    def children(self) -> list["Block"]:
        for rel in self.relationships:
            if rel[RelationshipDictKeys.TYPE] == RelationType.CHILD:
                return [Block(self._block_map[id], self._block_map) for id in rel.get(RelationshipDictKeys.IDS, [])]
        return []

    @property
    def value_blocks(self) -> list["Block"]:
        for rel in self.relationships:
            if rel[RelationshipDictKeys.TYPE] == RelationType.VALUE:
                return [Block(self._block_map[id], self._block_map) for id in rel.get(RelationshipDictKeys.IDS, [])]
        return []

    @property
    def field_type(self) -> DataTypeCode:
        for child in self.children:
            if child.block_type == BlockType.SELECTION_ELEMENT:
                return DataTypeCode.CHECKMARK
        return DataTypeCode.STRING

    @property
    def text(self) -> str:
        return " ".join(child.word for child in self.children if child.block_type == BlockType.WORD).strip()

    @property
    def coordinates(self) -> Coordinates:
        coords = self._block[BlockDictKeys.GEOMETRY]["BoundingBox"]
        return [coords["Left"], coords["Top"], coords["Width"], coords["Height"]]

    @property
    def markup(self) -> dict[DataTypeCode, list[tuple[str, Coordinates]]]:
        values = self.value_blocks
        if not values:
            return {}

        key_text = self.text
        fields = defaultdict(list)
        for value in values:
            fields[value.field_type].append((key_text, value.coordinates))
        return fields
