import logging
from typing import Iterable, Optional

from ..model import DocumentImage, MatchedImage, TemplateImage
from .interface import IMatcher
from .key_points_detector import KeyPointsDetector
from .points_matcher import PointsMatcher

__all__ = ["OrderingMatcher"]


class OrderingMatcher(IMatcher):
    def __init__(
        self,
        feature_extractor=None,
        feature_matcher=None,
        distance_threshold: Optional[float] = None,
        min_match_count: Optional[int] = None,
    ):
        self._points_detector = KeyPointsDetector(feature_extractor)
        self._points_matcher = PointsMatcher(feature_matcher, distance_threshold, min_match_count)
        self._logger = logging.getLogger(self.__class__.__name__)

    def match(
        self, document_id: int, document_images: list[DocumentImage], template_images: list[TemplateImage]
    ) -> Iterable[MatchedImage]:
        self._logger.info("Matching has been started for document `%s`", document_id)
        with self._points_detector:
            yield from self._match(zip(document_images, template_images))

    def _match(self, image_pairs: Iterable[tuple[DocumentImage, TemplateImage]]) -> Iterable[MatchedImage]:
        for document_image, template_image in image_pairs:
            if matched_image := self._get_matched_image(document_image, template_image):
                yield matched_image

    def _get_matched_image(
        self,
        document_image: DocumentImage,
        template_image: TemplateImage,
    ) -> Optional[MatchedImage]:
        if template_image.markups:
            document_key_points = self._points_detector.detect(document_image)
            if not document_key_points:
                return None

            template_key_points = self._points_detector.detect(template_image)
            if not template_key_points:
                return None

            match_result = self._points_matcher.match(document_key_points, template_key_points)
            if not match_result:
                return None

            return MatchedImage.build_from(
                document_image=document_image,
                template_image=template_image,
                match=match_result,
            )

        return None
