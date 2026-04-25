from dataclasses import dataclass

import cv2
import numpy as np
from numpy.typing import NDArray

from deps_template.application.template_extraction.model.image.abstract_image import (
    Image,
)

__all__ = [
    "Match",
]


@dataclass(frozen=True)
class Match:
    value: NDArray

    def get_inverse_homography_matrix(self) -> NDArray:
        return np.linalg.inv(self.value)

    def warp_image(self, image1: Image, image2: Image) -> NDArray:
        return cv2.warpPerspective(
            image1.content,
            self.value,
            (image2.shape.width, image2.shape.height),
        )
