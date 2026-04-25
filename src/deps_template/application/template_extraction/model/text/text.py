from dataclasses import dataclass
from typing import Iterable

from deps_unified_data.model import PositionalText

from .abstract_text import Text
from .word import *

__all__ = [
    "OCRedText",
    "ImageText",
]


@dataclass(frozen=True)
class ImageText(Text):
    @classmethod
    def _extract_words(cls, text_lines: Iterable[PositionalText]) -> Iterable[ImageWord]:
        return (
            ImageWord(
                x=wordbox.bbox.x,
                y=wordbox.bbox.y,
                h=wordbox.bbox.h,
                w=wordbox.bbox.w,
                content=wordbox.word.content,
                confidence=wordbox.word.confidence,
            )
            for positional_text in text_lines
            for wordbox in positional_text.wordboxes
        )


@dataclass(frozen=True)
class OCRedText(Text):
    @classmethod
    def _extract_words(cls, text_lines: Iterable[OCRedWord]) -> Iterable[ImageWord]:
        return text_lines
