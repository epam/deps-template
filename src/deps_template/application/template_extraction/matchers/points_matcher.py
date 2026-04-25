from typing import Optional

import cv2
import numpy as np

from ..model import Match
from .dtos import KeyPointsObject


# Implementation got from
# https://opencv24-python-tutorials.readthedocs.io/en/latest/py_tutorials/py_feature2d/py_feature_homography/py_feature_homography.html   # noqa: E501
class PointsMatcher:
    _DISTANCE_THRESHOLD = 0.8
    _MIN_MATCH_COUNT = 10
    _RANSAC_REPROJ_THRESHOLD = 0.5

    def __init__(
        self,
        feature_matcher=None,
        distance_threshold: Optional[float] = None,
        min_match_count: Optional[int] = None,
    ):
        self._feature_matcher = feature_matcher or cv2.BFMatcher(cv2.NORM_HAMMING)
        self._distance_threshold = distance_threshold or self._DISTANCE_THRESHOLD
        self._min_match_count = min_match_count or self._MIN_MATCH_COUNT

    def match(self, points1: KeyPointsObject, points2: KeyPointsObject) -> Optional[Match]:
        try:
            matches = self._feature_matcher.knnMatch(points1.descriptors, points2.descriptors, k=2)
        except Exception:
            return None

        good = []
        for m, n in matches:
            if m.distance < self._distance_threshold * n.distance:
                good.append(m)
        if len(good) > self._min_match_count:
            src_pts = np.array(
                [points1.key_points[i.queryIdx].pt for i in good],
                dtype=np.float32,
            ).reshape(-1, 1, 2)
            dst_pts = np.array(
                [points2.key_points[j.trainIdx].pt for j in good],  # type: ignore
                dtype=np.float32,
            ).reshape(-1, 1, 2)

            homography_matrix, _ = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, self._RANSAC_REPROJ_THRESHOLD)

            return Match(value=homography_matrix)
        return None
