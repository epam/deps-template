import logging
from dataclasses import dataclass

from deps_extracted_data.model import (
    Bbox,
    ExtractedData,
    GenericData,
    SourceBboxCoordinates,
    String,
)

from deps_template.domain.model import DataTypeCode

from ..model import ImageRegion, OCRedText, OCRedWord
from .interface import IFieldExtractor

logger = logging.getLogger(__name__)

__all__ = ["StringFieldExtractor"]


@dataclass
class _ExtractedResult:
    content: str
    confidence: float


class StringFieldExtractor(IFieldExtractor):
    field_type = DataTypeCode.STRING

    def extract_field(
        self,
        image_region: ImageRegion,
        ocred_words: tuple[OCRedWord, ...],
        extracted_data: ExtractedData,
    ) -> None:
        text = OCRedText.build_from(ocred_words, image_region.coordinate)

        extracted_generic_data = GenericData.with_bbox_coordinates(
            value=text.content,
            confidence=text.confidence,
            coordinates=[
                SourceBboxCoordinates(
                    value=image_region.source_id,
                    bboxes=[
                        Bbox(
                            x=image_region.coordinate.x,
                            y=image_region.coordinate.y,
                            w=image_region.coordinate.w,
                            h=image_region.coordinate.h,
                        )
                    ],
                )
            ],
        )

        extracted_data_field = extracted_data.get(image_region.field_code)

        if extracted_data_field:
            extracted_data_field.data.merge(extracted_generic_data)
        else:
            extracted_data.add_string(
                String(
                    field_code=image_region.field_code,
                    data=extracted_generic_data,
                )
            )
