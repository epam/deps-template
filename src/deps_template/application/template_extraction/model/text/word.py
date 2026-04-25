from dataclasses import dataclass
from functools import cached_property

__all__ = [
    "OCRedWord",
    "ImageWord",
]


@dataclass(frozen=True)
class ImageWord:
    x: float
    y: float
    h: float
    w: float
    content: str
    confidence: float

    @cached_property
    def y_max(self) -> float:
        return self.y + self.h

    @cached_property
    def x_max(self) -> float:
        return self.x + self.w

    @cached_property
    def y_center(self) -> float:
        return self.y + self.h / 2.0  # noqa: WPS432

    @cached_property
    def x_center(self) -> float:
        return self.x + self.w / 2.0  # noqa: WPS432


@dataclass(frozen=True)
class OCRedWord(ImageWord):
    pass
