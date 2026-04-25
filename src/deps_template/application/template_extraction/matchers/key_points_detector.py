from functools import cache
from typing import Optional

import cv2

from ..model.image.abstract_image import Image
from .dtos import KeyPointsObject


# Implementation got from
# https://opencv24-python-tutorials.readthedocs.io/en/latest/py_tutorials/py_feature2d/py_feature_homography/py_feature_homography.html   # noqa: E501
class KeyPointsDetector:
    def __init__(self, feature_extractor=None):
        self._feature_extractor = feature_extractor or cv2.AKAZE_create()

    def __enter__(self) -> "KeyPointsDetector":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.clear_cache()

    @cache  # noqa: B019
    def detect(self, image: Image) -> Optional[KeyPointsObject]:
        kp, des = self._feature_extractor.detectAndCompute(image.content, None)
        if (kp is not None) and (des is not None):
            return KeyPointsObject(
                key_points=kp,
                descriptors=des,
            )
        return None

    @classmethod
    def clear_cache(cls) -> None:
        cls.detect.cache_clear()
