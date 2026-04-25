from random import random

from deps_extracted_data.model import (
    Bbox,
    Checkbox,
    CheckboxValue,
    ExtractedData,
    GenericData,
    SourceBboxCoordinates,
    String,
)

from deps_template.application.template_extraction.extractors.interface import (
    IFieldExtractor,
)
from deps_template.application.template_extraction.model import ImageRegion, OCRedWord
from deps_template.domain.model import DataTypeCode

__all__ = [
    "FakeStringExtractor",
    "FakeCheckMarkExtractor",
    "FakeDateExtractor",
]


class FakeStringExtractor(IFieldExtractor):
    field_type = DataTypeCode.STRING

    def extract_field(
        self, image_region: ImageRegion, ocred_words: tuple[OCRedWord, ...], extracted_data: ExtractedData
    ) -> None:
        extracted_data.add_string(
            string=String(
                field_code=image_region.field_code,
                data=GenericData.with_bbox_coordinates(
                    value=image_region.image_text.content,
                    confidence=image_region.image_text.confidence,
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


class FakeCheckMarkExtractor(IFieldExtractor):
    field_type = DataTypeCode.CHECKMARK

    def extract_field(
        self, image_region: ImageRegion, ocred_words: tuple[OCRedWord, ...], extracted_data: ExtractedData
    ) -> None:
        extracted_data.add_checkbox(
            checkbox=Checkbox(
                field_code=image_region.field_code,
                data=GenericData.with_bbox_coordinates(
                    value=CheckboxValue.CHECKED,
                    confidence=random(),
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


class FakeDateExtractor(IFieldExtractor):
    field_type = DataTypeCode.DATE

    def extract_field(
        self, image_region: ImageRegion, ocred_words: tuple[OCRedWord, ...], extracted_data: ExtractedData
    ) -> None:
        extracted_data.add_string(
            string=String(
                field_code=image_region.field_code,
                data=GenericData.with_bbox_coordinates(
                    value=image_region.image_text.content,
                    confidence=image_region.image_text.confidence,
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
