from abc import ABC, abstractmethod

from deps_extracted_data.model import ExtractedData

from deps_template.domain.model import DataTypeCode

from ..model import ImageRegion, OCRedWord

__all__ = ["IFieldExtractor"]


class IFieldExtractor(ABC):
    field_type: DataTypeCode

    @abstractmethod
    def extract_field(
        self,
        image_region: ImageRegion,
        ocred_words: tuple[OCRedWord, ...],
        extracted_data: ExtractedData,
    ) -> None:
        pass
