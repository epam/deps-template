from typing import Any, Optional

from deps_template.api.auth import get_current_user_tenant
from deps_template.domain.model import Coordinates, ExtractedMarkup
from deps_template.infrastructure.services.proxies import FieldData

__all__ = ["AutoMarkupSagaData", "FieldMarkups"]

FieldMarkups = dict[str, dict[str, list[Coordinates]]]


class AutoMarkupSagaData:
    def __init__(
        self,
        version_id: str,
        template_id: str,
        *,
        extracted_markup: Optional[ExtractedMarkup] = None,
        field_markups: Optional[FieldMarkups] = None,
        fields: Optional[list[FieldData]] = None,
        tenant_id: Optional[str] = None,
    ) -> None:
        self.version_id = version_id
        self.template_id = template_id
        self.extracted_markup = extracted_markup
        self.tenant_id = tenant_id or get_current_user_tenant()
        self.field_markups = field_markups
        self.fields = fields or []

    def to_dict(self) -> dict[str, Any]:
        fields_to_dict = [{"id": field.id, "name": field.name, "type": field.type.value} for field in self.fields]
        return {
            "template_id": self.template_id,
            "version_id": self.version_id,
            "extracted_markup": self.extracted_markup,
            "tenant_id": self.tenant_id,
            "field_markups": self.field_markups,
            "fields": fields_to_dict,
        }

    @classmethod
    def from_dict(cls, raw_data: dict[str, Any]) -> "AutoMarkupSagaData":
        fields_from_dict = [
            FieldData(id=raw_field["id"], name=raw_field["name"], type=raw_field["type"])
            for raw_field in raw_data.get("fields") or []
        ]
        return cls(
            template_id=raw_data["template_id"],
            version_id=raw_data["version_id"],
            extracted_markup=raw_data.get("extracted_markup"),
            tenant_id=raw_data.get("tenant_id"),
            field_markups=raw_data.get("field_markups"),
            fields=fields_from_dict,
        )
