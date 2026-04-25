import logging
from typing import Iterable, Optional, Union

from ..model import DocumentImage, MatchedImage, TemplateImage
from .interface import IMatcher
from .key_points_detector import KeyPointsDetector
from .points_matcher import PointsMatcher

__all__ = ["FirstConcurrenceMatcher"]


class FirstConcurrenceMatcher(IMatcher):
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
            yield from self._match(document_images, template_images)

    def _match(
        self, document_images: Iterable[DocumentImage], template_images: Iterable[TemplateImage]
    ) -> Iterable[MatchedImage]:
        used_template_images = set()
        for document_image in document_images:
            remaining_template_images = filter(
                lambda template_image: template_image.id not in used_template_images, template_images
            )
            template_image_id, matched_image = self._match_with_templates(document_image, remaining_template_images)
            if template_image_id:
                used_template_images.add(template_image_id)
                yield matched_image

    def _match_with_templates(
        self,
        document_image: DocumentImage,
        template_images: Iterable[TemplateImage],
    ) -> Union[tuple[str, MatchedImage], tuple[None, None]]:
        document_key_points = self._points_detector.detect(document_image)
        if not document_key_points:
            return None, None

        for template_image in template_images:
            template_key_points = self._points_detector.detect(template_image)
            if not template_key_points:
                continue

            match_result = self._points_matcher.match(document_key_points, template_key_points)
            if not match_result:
                continue

            matched_image = MatchedImage.build_from(
                document_image=document_image,
                template_image=template_image,
                match=match_result,
            )
            return template_image.id, matched_image

        return None, None
