from typing import Literal, TypedDict, Union

__all__ = [
    "BlockDict",
    "BoundingBoxDict",
    "GeometryDict",
    "RelationshipDict",
    "BlockDictKeys",
    "RelationshipDictKeys",
]


RelationType = Union[Literal["VALUE"], Literal["CHILD"]]


class RelationshipDictKeys:
    IDS = "Ids"
    TYPE = "Type"


class BoundingBoxDict(TypedDict):
    Top: float
    Left: float
    Width: float
    Height: float


class GeometryDict(TypedDict):
    BoundingBox: BoundingBoxDict


class RelationshipDict(TypedDict):
    Type: RelationType
    Ids: list[str]


class BlockDict(TypedDict):
    Id: str
    BlockType: str
    EntityTypes: list[str]
    Relationships: list[RelationshipDict]
    Geometry: GeometryDict
    Text: str


class BlockDictKeys:
    ID = "Id"
    BLOCK_TYPE = "BlockType"
    RELATIONSHIPS = "Relationships"
    GEOMETRY = "Geometry"
    TEXT = "Text"
    ENTITY_TYPES = "EntityTypes"
