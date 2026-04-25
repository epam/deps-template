from abc import ABC, abstractmethod
from typing import Iterable

from ..model import DocumentImage, MatchedImage, TemplateImage

__all__ = ["IMatcher"]


class IMatcher(ABC):
    @abstractmethod
    def match(
        self, document_id: int, document_images: list[DocumentImage], template_images: list[TemplateImage]
    ) -> Iterable[MatchedImage]:
        pass
