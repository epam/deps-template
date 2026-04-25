from typing import Optional

from deps_template.domain.guards import Guard, ImmutableCheck

from ..shared import EntityId
from .coordinate import Coordinate
from .data_type_code import DataTypeCode
from .markup import Markup

__all__ = ["ReferencePage"]


class ReferencePage:
    id = Guard[EntityId](EntityId, ImmutableCheck())
    blob_name = Guard[str](str)
    markups = Guard[dict[str, Markup]](dict, ImmutableCheck())
    order = Guard[int](int, ImmutableCheck())

    def __init__(
        self,
        id_: EntityId,
        blob_name: str,
        order: int,
        *,
        markups: Optional[list[Markup]] = None,
    ) -> None:
        self.id = id_
        self.blob_name = blob_name
        self.order = order
        self.markups = {} if markups is None else {markup.code: markup for markup in markups}

    def __eq__(self, other: object) -> bool:
        return isinstance(other, self.__class__) and self.id == other.id

    def save_markup(
        self,
        code: str,
        type_: DataTypeCode,
        coordinates: list[Coordinate],
    ) -> None:
        self.markups[code] = Markup(
            code=code,
            type_=type_,
            coordinates=coordinates,
        )

    def delete_markup(self, code: str) -> None:
        del self.markups[code]

    def delete_all_markups(self) -> None:
        self.markups.clear()
