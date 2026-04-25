from dataclasses import dataclass
from typing import Iterable, Optional

import cv2
import numpy as np
from numpy.typing import NDArray

from deps_template.application.template_extraction.model.match import Match
from deps_template.application.template_extraction.model.text import ImageText
from deps_template.domain.model import Coordinate, Markup

from .abstract_image import AbsoluteCoordinate, Image
from .document_image import DocumentImage
from .template_image import TemplateImage

__all__ = [
    "ImageRegion",
]


@dataclass(frozen=True)
class ImageRegion(Image):
    coordinate: Coordinate
    field_code: str
    field_type: str
    source_id: str
    image_text: Optional[ImageText] = None

    @classmethod
    def bulk_build_from(
        cls,
        document_image: DocumentImage,
        template_image: TemplateImage,
        match: Match,
    ) -> Iterable["ImageRegion"]:
        inverse_homography_matrix = match.get_inverse_homography_matrix()
        warped_image = match.warp_image(document_image, template_image)
        for markup in template_image.markups:
            yield from cls._build_images(
                document_image=document_image,
                template_image=template_image,
                markup=markup,
                inverse_homography_matrix=inverse_homography_matrix,
                warped_image=warped_image,
            )

    @classmethod
    def _build_images(
        cls,
        document_image: DocumentImage,
        template_image: TemplateImage,
        markup: Markup,
        inverse_homography_matrix: NDArray,
        warped_image: NDArray,
    ) -> Iterable["ImageRegion"]:
        for coordinate in markup.coordinates:
            template_abs_coordinate = template_image.get_absolute_coordinates(coordinate)
            region_coordinate = cls._get_matched_coordinate(
                document_image=document_image,
                abs_coordinate=template_abs_coordinate,
                inverse_homography_matrix=inverse_homography_matrix,
            )
            yield cls(
                content=cls._create_cropped_image(
                    abs_coordinate=template_abs_coordinate,
                    warped_image=warped_image,
                ),
                coordinate=region_coordinate,
                field_code=markup.code,
                field_type=markup.type,
                source_id=document_image.id,
                image_text=ImageText.build_from(
                    document_image.positional_text,
                    region_coordinate,
                )
                if document_image.positional_text
                else None,
            )

    @staticmethod
    def _get_matched_coordinate(
        document_image: DocumentImage,
        abs_coordinate: AbsoluteCoordinate,
        inverse_homography_matrix: NDArray,
    ) -> Coordinate:
        # this transformation got from official OpenCV implementation (link in `Matcher` implementation)
        pts = np.float32(
            [
                [abs_coordinate.x0, abs_coordinate.y0],
                [abs_coordinate.x0, abs_coordinate.y1 - 1],
                [abs_coordinate.x1 - 1, abs_coordinate.y1 - 1],
                [abs_coordinate.x1 - 1, abs_coordinate.y0],
            ]  # type: ignore
        ).reshape(-1, 1, 2)
        new_points = cv2.perspectiveTransform(pts, inverse_homography_matrix)

        x_points = new_points[..., 0]
        y_points = new_points[..., 1]
        x_points = x_points.clip(0, document_image.shape.width)
        y_points = y_points.clip(0, document_image.shape.height)

        return Coordinate(
            x=float(np.min(x_points) / document_image.shape.width),
            y=float(np.min(y_points) / document_image.shape.height),
            w=float((np.max(x_points) - np.min(x_points)) / document_image.shape.width),
            h=float((np.max(y_points) - np.min(y_points)) / document_image.shape.height),
        )

    @staticmethod
    def _create_cropped_image(
        abs_coordinate: AbsoluteCoordinate,
        warped_image: NDArray,
    ) -> np.ndarray:
        return warped_image[
            abs_coordinate.y0 : abs_coordinate.y1,  # noqa: E203 - whitespace before ':'
            abs_coordinate.x0 : abs_coordinate.x1,  # noqa: E203 - whitespace before ':'
        ]
