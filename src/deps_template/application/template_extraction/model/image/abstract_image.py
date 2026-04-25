from abc import ABC, ABCMeta
from dataclasses import dataclass

import cv2
import numpy as np
from numpy.typing import NDArray

from deps_template.domain.model import Coordinate


@dataclass
class ImageShape:
    height: int
    width: int


@dataclass
class AbsoluteCoordinate:
    x0: int
    y0: int
    x1: int
    y1: int


class ImageMeta(ABCMeta):
    def __call__(cls, *args, **kwargs):
        if args:
            raise TypeError(f"Positional arguments are not allowed for {cls.__name__}")

        return super().__call__(*args, **kwargs)


@dataclass(frozen=True)
class Image(ABC, metaclass=ImageMeta):
    content: NDArray

    @property
    def as_bytes(self) -> bytes:
        success, buffer = cv2.imencode(".png", self.content)
        if not success:
            raise ValueError("Failed to encode image content as PNG bytes")
        return buffer.tobytes()

    @property
    def shape(self) -> ImageShape:
        return ImageShape(height=self.content.shape[0], width=self.content.shape[1])

    def get_absolute_coordinates(self, coordinate: Coordinate) -> AbsoluteCoordinate:
        left = self.shape.width * coordinate.x
        top = self.shape.height * coordinate.y
        width = self.shape.width * coordinate.w
        height = self.shape.height * coordinate.h

        return AbsoluteCoordinate(
            x0=int(left),
            y0=int(top),
            x1=int(left + width),
            y1=int(top + height),  # noqa: WPS221
        )

    @classmethod
    def _get_grayscale_array(cls, bytes_content: bytes) -> NDArray:
        return cv2.imdecode(np.frombuffer(bytes_content, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
