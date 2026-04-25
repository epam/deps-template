from deps_template.domain.guards import Guard, ImmutableCheck

from .coordinate import Coordinate
from .data_type_code import DataTypeCode

__all__ = ["Markup"]


class Markup:
    code = Guard[str](str, ImmutableCheck())
    type = Guard[DataTypeCode](DataTypeCode, ImmutableCheck())
    coordinates = Guard[list[Coordinate]](list, ImmutableCheck())

    def __init__(
        self,
        code: str,
        type_: DataTypeCode,
        coordinates: list[Coordinate],
    ) -> None:
        self.code = code
        self.type = type_
        self.coordinates = coordinates

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, self.__class__)
            and self.code == other.code
            and self.type == other.type
            and self.coordinates == other.coordinates
        )
