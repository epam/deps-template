from typing import Optional

from deps_extracted_data.model import ExtractedData, ExtractedDataFactory
from deps_unified_data.model import UnifiedData

from deps_template.api.auth import get_current_user_tenant
from deps_template.domain.interfaces.repositories import (
    ITemplateRepository,
    IVersionRepository,
)
from deps_template.domain.model import Version
from deps_template.infrastructure.services.proxies import FileStorageProxy, UnifierProxy

from .extraction_manager import TemplateExtractionManager
from .matchers.interface import IMatcher
from .model import DocumentImage, TemplateImage

__all__ = ["TemplateExtractor"]


class TemplateExtractor:
    def __init__(
        self,
        file_storage: FileStorageProxy,
        unifier_proxy: UnifierProxy,
        template_repository: ITemplateRepository,
        version_repository: IVersionRepository,
        matcher: IMatcher,
        extractor: TemplateExtractionManager,
    ):
        self._file_storage = file_storage
        self._unifier_proxy = unifier_proxy

        self._template_repository = template_repository
        self._version_repository = version_repository

        self._matcher = matcher
        self._extractor = extractor

    def evaluate(
        self,
        document_id: int,
        template_id: str,
        version_id: str,
        engine: Optional[str] = None,
        language: Optional[str] = None,
    ) -> ExtractedData:
        tenant_id = get_current_user_tenant()
        template = self._template_repository.template_of_id(template_id, tenant_id)
        version = self._find_version(version_id, template_id)
        unified_data = self._unifier_proxy.find_unified_data_by_document_id(document_id)
        document_images = self._prepare_document_images(unified_data)
        template_images = self._prepare_template_images(version)

        engine = engine or template.engine
        language = language or template.language

        extracted_data = ExtractedDataFactory.make_extracted_data(document_id=document_id)
        matched_images = self._matcher.match(
            document_id=document_id, document_images=document_images, template_images=template_images
        )
        for matched_image in matched_images:
            self._extractor.extract_areas(
                engine=engine,
                language=language,
                matched_image=matched_image,
                extracted_data=extracted_data,
            )
        return extracted_data

    def _prepare_document_images(self, unified_data: UnifiedData) -> list[DocumentImage]:
        last_preprocessed_images = {image.page: image for image in unified_data.images if image.original_image_id}
        return [
            DocumentImage.from_bytes(
                bytes_content=self._file_storage.download_content(image.blob_name),
                id_=image.id.value,
                positional_text=tuple(unified_data.find_position_text_for(image_id=image.original_image_id)),
            )
            for page, image in last_preprocessed_images.items()
        ]

    def _prepare_template_images(self, version: Version) -> list[TemplateImage]:
        return [
            TemplateImage.from_bytes(
                bytes_content=self._file_storage.download_content(reference_page.blob_name),
                id_=reference_page.id.value,
                markups=tuple(reference_page.markups.values()),
            )
            for reference_page in version.reference_pages.values()
        ]

    def _find_version(self, version_id: Optional[str], template_id: str) -> Version:
        if version_id:
            return self._version_repository.version_of_id(version_id, template_id)
        return self._version_repository.newest_version_of_template(template_id)
