from typing import Protocol

from .data_type_code import DataTypeCode

__all__ = ["MarkupExtraction", "ExtractedMarkup", "Coordinates"]


Coordinates = list[float]
ExtractedMarkup = dict[str, dict[DataTypeCode, list[tuple[str, Coordinates]]]]


class MarkupExtraction(Protocol):
    def extract_markups(self, blob_names: list[str]) -> ExtractedMarkup:
        pass
