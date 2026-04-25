from io import BytesIO

from deps_extracted_data.model import (
    Bbox,
    Checkbox,
    CheckboxValue,
    ExtractedData,
    GenericData,
    SourceBboxCoordinates,
)

from deps_template.domain.model import DataTypeCode
from deps_template.infrastructure.services.proxies import OMRProxy

from ..model import ImageRegion, OCRedWord
from .interface import IFieldExtractor

__all__ = ["CheckmarkFieldExtractor"]


class CheckmarkFieldExtractor(IFieldExtractor):
    field_type = DataTypeCode.CHECKMARK

    def __init__(self, omr_proxy: OMRProxy):
        self._omr_proxy = omr_proxy

    def extract_field(
        self,
        image_region: ImageRegion,
        ocred_words: tuple[OCRedWord, ...],
        extracted_data: ExtractedData,
    ) -> None:
        with BytesIO(image_region.as_bytes) as image_bytes:
            omr_result = self._omr_proxy.classify_from_file(image_bytes)
        extracted_data.add_checkbox(
            checkbox=Checkbox(
                field_code=image_region.field_code,
                data=GenericData.with_bbox_coordinates(
                    value=CheckboxValue.create(omr_result.value),
                    confidence=omr_result.confidence,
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
                ),
            )
        )
