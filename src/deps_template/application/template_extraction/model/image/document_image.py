from dataclasses import dataclass

from deps_unified_data.model import PositionalText
from numpy import array_equal

from .abstract_image import Image

__all__ = [
    "DocumentImage",
]


@dataclass(frozen=True)
class DocumentImage(Image):
    id: str
    positional_text: tuple[PositionalText]

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other) -> bool:
        return isinstance(other, DocumentImage) and array_equal(self.content, other.content)

    @classmethod
    def from_bytes(cls, bytes_content: bytes, id_: str, positional_text: tuple[PositionalText]) -> "DocumentImage":
        return cls(
            content=cls._get_grayscale_array(bytes_content),
            id=id_,
            positional_text=positional_text,
        )
