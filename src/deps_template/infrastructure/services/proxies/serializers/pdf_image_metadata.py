from typing import Optional

from deps_unified_data import Bbox, PositionalText, WordBox
from pydantic import BaseModel, ConfigDict, Field

__all__ = ["PdfImageMetadata"]


class _Bbox(BaseModel):
    x: float = Field(..., ge=0, le=1)
    y: float = Field(..., ge=0, le=1)
    w: float = Field(..., ge=0, le=1)
    h: float = Field(..., ge=0, le=1)

    @classmethod
    def from_model(cls, bbox: Bbox) -> "_Bbox":
        return cls(x=bbox.x, y=bbox.y, w=bbox.w, h=bbox.h)


class _WordBox(BaseModel):
    content: str
    bbox: _Bbox
    confidence: float = Field(1.0, ge=0, le=1.0)

    @classmethod
    def from_model(cls, wordbox: WordBox) -> "_WordBox":
        return cls(
            content=wordbox.word.content,
            bbox=_Bbox.from_model(wordbox.bbox),
            confidence=wordbox.word.confidence,
        )


class _TextLine(BaseModel):
    id: int
    wordboxes: list[_WordBox] = Field(..., alias="wordBoxes")

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_positional_text(cls, line_id: int, positional_text: PositionalText):
        return cls(
            id=line_id,
            wordboxes=[_WordBox.from_model(wordbox) for wordbox in positional_text.wordboxes],
        )


class PdfImageMetadata(BaseModel):
    width: int
    height: int
    textlines_v2: list[_TextLine]

    @classmethod
    def from_positional_text(
        cls,
        image_height: int,
        image_width: int,
        positional_text: Optional[tuple[PositionalText]] = None,
    ) -> "PdfImageMetadata":
        return cls(
            width=image_width,
            height=image_height,
            textlines_v2=[_TextLine.from_positional_text(line_id, text) for line_id, text in enumerate(positional_text)]
            if positional_text
            else [],
        )
