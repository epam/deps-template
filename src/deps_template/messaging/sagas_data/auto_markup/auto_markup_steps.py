import logging
from collections import defaultdict

from deps_template.application.template import TemplateService
from deps_template.application.version import VersionService
from deps_template.domain.model import DataTypeCode, MarkupExtraction
from deps_template.infrastructure.services.proxies import ExtractionProxy, FieldData

from .auto_markup import AutoMarkupSagaData, FieldMarkups

__all__ = ["AutoMarkupSteps"]


class AutoMarkupSteps:
    MAX_FIELD_NAME_LENGTH = 100

    def __init__(
        self,
        markup_extraction: MarkupExtraction,
        version_service: VersionService,
        template_service: TemplateService,
        extraction_proxy: ExtractionProxy,
    ):
        self._markup_extraction = markup_extraction
        self._version_service = version_service
        self._template_service = template_service
        self._extraction_proxy = extraction_proxy

        self._logger = logging.getLogger(self.__class__.__name__)

    def implement_markup(self, data: AutoMarkupSagaData) -> None:
        version = self._version_service.get_version(
            version_id=data.version_id,
            template_id=data.template_id,
            tenant_id=data.tenant_id,
        )
        if self._extraction_proxy.get_extractor_fields(template_id=data.template_id):
            raise RuntimeError(f"Template {data.template_id} already has fields, auto markup cancelled")

        blob_names = [rp.blob_name for rp in version.reference_pages.values()]
        data.extracted_markup = self._markup_extraction.extract_markups(blob_names)

    def add_fields(self, data: AutoMarkupSagaData) -> None:
        field_markups = self._create_fields_with_markup(data)

        if field_markups:
            data.field_markups = field_markups

    def save_markups(self, data: AutoMarkupSagaData) -> None:
        if not data.field_markups:
            return

        version = self._version_service.get_version(
            version_id=data.version_id,
            template_id=data.template_id,
            tenant_id=data.tenant_id,
        )
        reference_pages_ids = {rp.blob_name: rp.id() for rp in version.reference_pages.values()}
        for blob_name, markups in data.field_markups.items():
            ref_page_id = reference_pages_ids[blob_name]
            markup_types = {field.id: field.type for field in data.fields}

            self._version_service.save_markups(
                version_id=data.version_id,
                template_id=data.template_id,
                tenant_id=data.tenant_id,
                reference_page_id=ref_page_id,
                markups=markups,
                markup_types=markup_types,
            )

    def delete_fields(self, data: AutoMarkupSagaData) -> None:
        field_codes_to_remove = [field.id for field in data.fields]

        self._extraction_proxy.delete_extractor_fields(template_id=data.template_id, field_codes=field_codes_to_remove)

    def _create_fields_with_markup(self, data: AutoMarkupSagaData) -> FieldMarkups:
        field_markups: FieldMarkups = defaultdict(dict)

        for blob_name, markups in data.extracted_markup.items():
            for field_type, markup_data_elements in markups.items():
                for index, markup_data in enumerate(markup_data_elements):
                    field_name, coordinates = markup_data
                    field_name = field_name or field_type
                    field = self._create_field(
                        template_id=data.template_id,
                        name=field_name[: self.MAX_FIELD_NAME_LENGTH],
                        type_=field_type,
                        order=index,
                    )
                    data.fields.append(field)
                    field_markups[blob_name][field.id] = [coordinates]

        return field_markups

    def _create_field(self, template_id: str, name: str, type_: str, order: int) -> FieldData:
        try:
            field = self._extraction_proxy.create_extractor_field(
                template_id=template_id,
                name=name,
                field_type=DataTypeCode(type_),
                description={},
                required=False,
                confidential=False,
                read_only=False,
                order=order,
            )

        except Exception as exc:
            self._logger.error(f"Field creation error: {str(exc)}", exc_info=True)
            raise RuntimeError(str(exc))

        return field
