from dataclasses import dataclass
from typing import Iterable, Optional

from deps_unified_data import PositionalText

from deps_template.application.template_extraction.model.match import Match

from .abstract_image import Image
from .document_image import DocumentImage
from .image_region import ImageRegion
from .template_image import TemplateImage

__all__ = [
    "MatchedImage",
]


@dataclass(frozen=True)
class MatchedImage(Image):
    regions: Iterable[ImageRegion]
    positional_text: Optional[tuple[PositionalText]] = None

    @classmethod
    def build_from(
        cls,
        document_image: DocumentImage,
        template_image: TemplateImage,
        match: Match,
    ) -> "MatchedImage":
        return cls(
            content=document_image.content,
            positional_text=document_image.positional_text,
            regions=ImageRegion.bulk_build_from(document_image, template_image, match),
        )
