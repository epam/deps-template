from uuid import uuid4

import factory.fuzzy

from deps_template.application.template_extraction.model import ImageRegion
from deps_template.domain.model import Coordinate, DataTypeCode

from .image_text import ImageTextFactory

__all__ = [
    "ImageRegionFactory",
]


class CoordinateFactory(factory.Factory):
    class Meta:
        model = Coordinate

    x = factory.fuzzy.FuzzyFloat(low=0, high=1, precision=6)
    y = factory.fuzzy.FuzzyFloat(low=0, high=1, precision=6)
    w = factory.LazyAttribute(lambda o: 1 - o.x)
    h = factory.LazyAttribute(lambda o: 1 - o.y)


class ImageRegionFactory(factory.Factory):
    class Meta:
        model = ImageRegion

    coordinate = factory.SubFactory(CoordinateFactory)
    field_code = factory.Faker("pystr")
    field_type = factory.fuzzy.FuzzyChoice(
        [DataTypeCode.STRING.value, DataTypeCode.CHECKMARK.value, DataTypeCode.DATE.value]
    )
    source_id = factory.LazyAttribute(lambda o: uuid4().hex)
    image_text = factory.SubFactory(ImageTextFactory)
