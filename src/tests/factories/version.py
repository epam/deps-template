from datetime import datetime

import factory
import factory.fuzzy as fuzzy
from faker import Faker

from deps_template.domain.model import (
    Coordinate,
    DataTypeCode,
    EntityId,
    Markup,
    ReferencePage,
    Version,
    VersionCreated,
)

__all__ = ["VersionFactory", "ReferencePageFactory", "CoordinateFactory", "MarkupFactory"]

fake = Faker()


class CoordinateFactory(factory.Factory):
    class Meta:
        model = Coordinate

    x = factory.Faker("pyfloat", min_value=0, max_value=0.7)
    y = factory.Faker("pyfloat", min_value=0, max_value=0.7)
    w = factory.Faker("pyfloat", min_value=0, max_value=0.2)
    h = factory.Faker("pyfloat", min_value=0, max_value=0.2)


class MarkupFactory(factory.Factory):
    class Meta:
        model = Markup

    code = factory.Faker("pystr")
    type_ = fuzzy.FuzzyChoice(DataTypeCode)
    coordinates = factory.LazyFunction(lambda: [CoordinateFactory() for _ in range(2)])


class ReferencePageFactory(factory.Factory):
    class Meta:
        model = ReferencePage

    id_ = factory.LazyAttribute(lambda x: EntityId(fake.pystr()))
    blob_name = factory.Faker("pystr")
    order = 1
    markups = factory.LazyFunction(lambda: [MarkupFactory() for _ in range(2)])


class VersionFactory(factory.Factory):
    class Meta:
        model = Version

    id_ = factory.LazyAttribute(lambda x: EntityId(fake.pystr()))
    template_id = factory.LazyAttribute(lambda x: EntityId(fake.pystr()))
    name = factory.Faker("pystr")
    created_at = factory.LazyFunction(lambda: datetime.now())
    reference_pages = factory.LazyFunction(lambda: [ReferencePageFactory(order=i) for i in range(1, 3)])
    description = factory.Faker("pystr")

    @classmethod
    def _adjust_kwargs(cls, **kwargs):
        kwargs["events"] = [
            VersionCreated(
                version_id=kwargs["id_"],
                template_id=kwargs["template_id"],
            )
        ]
        return kwargs
