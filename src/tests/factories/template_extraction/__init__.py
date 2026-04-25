# type: ignore

from .document_image import *
from .image_region import *
from .image_text import *
from .matched_image import *
from .template_image import *

__all__ = (
    document_image.__all__
    + image_region.__all__
    + image_text.__all__
    + matched_image.__all__
    + template_image.__all__
)
