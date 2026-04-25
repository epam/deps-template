from pydantic import Field

from deps_template.domain.model import Coordinate, DataTypeCode, Markup

from .configured_base_serializer import ConfiguredBaseSerializer

__all__ = ["AddMarkupRequest", "GetMarkupResponse"]


class AddMarkupRequest(ConfiguredBaseSerializer):
    reference_page: str = Field(..., alias="referencePage")
    markups: dict[str, list[list[float]]] = Field(default_factory=dict)
    markup_types: dict[str, DataTypeCode] = Field(default_factory=dict, alias="markupTypes")


class CoordinateSerializer(ConfiguredBaseSerializer):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    w: float = Field(ge=0, le=1)
    h: float = Field(ge=0, le=1)

    @classmethod
    def from_model(cls, coord: Coordinate) -> "CoordinateSerializer":
        return cls(x=coord.x, y=coord.y, w=coord.w, h=coord.h)


class GetMarkupResponse(ConfiguredBaseSerializer):
    code: str
    type: str
    coordinates: list[CoordinateSerializer]

    @classmethod
    def from_model(cls, markup: Markup) -> "GetMarkupResponse":
        return cls(
            code=markup.code,
            type=markup.type,
            coordinates=[CoordinateSerializer.from_model(coordinate) for coordinate in markup.coordinates],
        )
