from uuid import uuid4

import cv2
import factory
import numpy as np

from deps_template.application.template_extraction.model import TemplateImage

from .utils import ImageFactory

__all__ = [
    "TemplateImageFactory",
]


class TemplateImageFactory(ImageFactory):
    class Meta:
        model = TemplateImage

    id = factory.LazyAttribute(lambda o: uuid4().hex)
    markups = factory.LazyAttribute(lambda o: ())
