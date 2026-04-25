import cv2
import factory
import numpy as np
from numpy.typing import NDArray

from deps_template.application.template_extraction.model.image.abstract_image import (
    Image,
)


def bytes_to_ndarray(content: bytes) -> NDArray:
    return cv2.imdecode(np.frombuffer(content, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)


class ImageFactory(factory.Factory):
    class Meta:
        model = Image

    @classmethod
    def from_bytes(cls, content: bytes, **kwargs) -> "Image":
        return cls(content=bytes_to_ndarray(content), **kwargs)
