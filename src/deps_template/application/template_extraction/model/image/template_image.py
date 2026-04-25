from dataclasses import dataclass

from numpy import array_equal

from deps_template.domain.model import Markup

from .abstract_image import Image

__all__ = [
    "TemplateImage",
]


@dataclass(frozen=True)
class TemplateImage(Image):
    id: str
    markups: tuple[Markup]

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other) -> bool:
        return isinstance(other, TemplateImage) and array_equal(self.content, other.content)

    @classmethod
    def from_bytes(cls, bytes_content: bytes, id_: str, markups: tuple[Markup]) -> "TemplateImage":
        return cls(
            content=cls._get_grayscale_array(bytes_content),
            id=id_,
            markups=markups,
        )
