import logging
from io import BytesIO
from typing import Optional

from deps_extracted_data.model import ExtractedData

from deps_template.domain.model import DataTypeCode
from deps_template.infrastructure.services.proxies import OCRProxy

from .extractors.interface import IFieldExtractor
from .model import MatchedImage, OCRedWord

_logger = logging.getLogger(__name__)

__all__ = ["TemplateExtractionManager"]


class TemplateExtractionManager:
    def __init__(
        self,
        default_extractors: list[IFieldExtractor],
        ocr_proxy: OCRProxy,
        extra_plugins: Optional[list[IFieldExtractor]] = None,
    ):
        self._field_type_extractors: dict[DataTypeCode, IFieldExtractor] = {
            extractor.field_type: extractor for extractor in default_extractors
        }

        # TODO: Aliaksei Yurkevich 02.11.2021 Rework extra plugins to pass from DI dependency
        if extra_plugins:
            for plugin in extra_plugins:
                self._field_type_extractors[plugin.field_type] = plugin
        self._ocr_proxy = ocr_proxy

    def extract_areas(
        self,
        engine: str,
        language: str,
        matched_image: MatchedImage,
        extracted_data: ExtractedData,
    ) -> None:
        ocred_words = self._ocr_image(matched_image, engine, language)

        for image_region in matched_image.regions:
            field_extractor = self._field_type_extractors.get(DataTypeCode(image_region.field_type))
            if not field_extractor:
                _logger.warning(f"Extractor for field type `{image_region.field_type}` wasn't registered")
                continue

            field_extractor.extract_field(
                image_region=image_region,
                ocred_words=ocred_words,
                extracted_data=extracted_data,
            )

    def _ocr_image(
        self,
        matched_image: MatchedImage,
        ocr_engine: str,
        language: str,
    ) -> tuple[OCRedWord, ...]:
        with BytesIO(matched_image.as_bytes) as image_bytes:
            ocr_result = self._ocr_proxy.extract_text(
                image=image_bytes,
                image_height=matched_image.shape.height,
                image_width=matched_image.shape.width,
                ocr_engine=ocr_engine,
                language=language,
                positional_text=matched_image.positional_text,
            )
        return tuple(
            OCRedWord(
                x=wordbox.bbox.x,
                y=wordbox.bbox.y,
                h=wordbox.bbox.h,
                w=wordbox.bbox.w,
                content=wordbox.content,
                confidence=wordbox.confidence,
            )
            for textline in ocr_result
            for wordbox in textline.word_boxes
        )
