import factory

from deps_template.application.template_extraction.model import MatchedImage

from .image_region import ImageRegionFactory
from .utils import ImageFactory

__all__ = [
    "MatchedImageFactory",
]


class MatchedImageFactory(ImageFactory):
    class Meta:
        model = MatchedImage

    regions = factory.LazyAttribute(lambda o: [ImageRegionFactory(content=o.content) for _ in range(3)])
