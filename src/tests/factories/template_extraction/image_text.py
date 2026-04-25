import factory.fuzzy

from deps_template.application.template_extraction.model import ImageText

__all__ = [
    "ImageTextFactory",
]


class ImageTextFactory(factory.Factory):
    class Meta:
        model = ImageText

    content = factory.fuzzy.FuzzyText()
    confidence = factory.fuzzy.FuzzyFloat(low=0, high=1)
