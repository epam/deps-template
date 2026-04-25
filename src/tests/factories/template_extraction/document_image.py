from uuid import uuid4

import cv2
import factory
import numpy as np

from deps_template.application.template_extraction.model import DocumentImage

from .utils import ImageFactory

__all__ = [
    "DocumentImageFactory",
]


class DocumentImageFactory(ImageFactory):
    class Meta:
        model = DocumentImage

    id = factory.LazyAttribute(lambda o: uuid4().hex)
    positional_text = factory.LazyAttribute(lambda o: tuple())
