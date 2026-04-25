from dataclasses import dataclass
from typing import Any

from deps_template.domain.model import DataTypeCode

__all__ = ["FieldData"]


@dataclass
class FieldData:
    id: str
    name: str
    type: DataTypeCode

    @classmethod
    def from_dict(cls, field_data: dict[str, Any]) -> "FieldData":
        return cls(
            id=field_data["pk"],
            name=field_data["name"],
            type=DataTypeCode(field_data["fieldType"]),
        )
