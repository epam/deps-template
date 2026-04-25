import logging
from typing import Any, Optional

from deps_extracted_data import ExtractedData
from deps_extracted_data.serializers.v1 import SerializedExtractedField

from deps_template.domain.model import DataTypeCode
from deps_template.infrastructure.exceptions import ExtractionProxyRequestError

from ..generic import GenericProxy
from .field_data import FieldData

__all__ = ["ExtractionProxy"]


class ExtractionProxy(GenericProxy):
    v1_url_suffix = "/api/extraction/v1"
    v2_url_suffix = "/api/extraction/v2"
    exception = ExtractionProxyRequestError
    DEFAULT_FIELD_ORDER: int = 0

    def __init__(self, base_url: str, timeout: int = 60, ssl_verify: bool = False) -> None:
        super().__init__(base_url)
        self._timeout = timeout
        self._ssl_verify = ssl_verify

        self._logger = logging.getLogger(self.__class__.__name__)

    def save_extracted_data(self, document_id: int, extracted_data: ExtractedData) -> None:
        url = f"{self._base_url}{self.v1_url_suffix}/extracted-data/{document_id}"

        json = [SerializedExtractedField.from_model(field).dict(by_alias=True) for field in extracted_data.fields]

        response = self._session.put(url, timeout=self._timeout, verify=self._ssl_verify, json=json)

        self._check_response(response)

    def create_extractor_field(
        self,
        template_id: str,
        name: str,
        field_type: DataTypeCode,
        description: Optional[dict[str, Any]],
        required: bool,
        confidential: bool,
        read_only: bool,
        order: Optional[int] = None,
    ) -> FieldData:
        url = f"{self._base_url}{self.v2_url_suffix}/document-types/{template_id}/extraction-fields"

        json = {
            "name": name,
            "type": field_type.value,
            "required": required,
            "confidential": confidential,
            "readOnly": read_only,
            "description": description,
            "order": order or self.DEFAULT_FIELD_ORDER,
        }

        response = self._session.post(url, timeout=self._timeout, verify=self._ssl_verify, json=json)
        self._check_response(response)

        return FieldData.from_dict(response.json())

    def delete_extractor_fields(
        self,
        template_id: str,
        field_codes: list[str],
    ) -> None:
        url = f"{self._base_url}{self.v2_url_suffix}/document-types/{template_id}/extraction-fields"

        response = self._session.delete(
            url, timeout=self._timeout, verify=self._ssl_verify, params={"fieldCodes": field_codes}
        )
        self._check_response(response)

    def get_extractor_fields(self, template_id: str) -> list[FieldData]:
        url = f"{self._base_url}{self.v1_url_suffix}/document-types/{template_id}"

        response = self._session.get(url, timeout=self._timeout, verify=self._ssl_verify)

        self._check_response(response)
        return [FieldData.from_dict(field) for field in response.json()["fields"]]
