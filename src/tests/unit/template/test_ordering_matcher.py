from random import randint

import pytest

from deps_template.application import OrderingMatcher
from deps_template.application.template_extraction.model import MatchedImage
from tests.factories import DocumentImageFactory, MarkupFactory, TemplateImageFactory
from tests.shared import get_binary_file_content


@pytest.mark.template_matcher
@pytest.mark.usefixtures("enable_ordering_template_matcher")
def test_ordering_matcher__selected(template_matcher):
    assert isinstance(template_matcher, OrderingMatcher)


@pytest.mark.parametrize(
    "config",
    (
        {
            "templates": ("TEMPLATE_IMAGE_PATH",),
            "images": ("TEST_IMAGE_PATH",),
            "markups": (),
            "expected_matches": 0,
        },
        {
            "templates": ("TEMPLATE_IMAGE_PATH",),
            "images": ("TEST_IMAGE_PATH",),
            "markups": (MarkupFactory(),),
            "expected_matches": 1,
        },
        {
            "templates": ("TEMPLATE_IMAGE_PATH", "TEMPLATE_IMAGE_PATH"),
            "images": ("IMAGE_PERSPECTIVE_PATH", "IMAGE_ROTATED_PATH"),
            "markups": (MarkupFactory(),),
            "expected_matches": 2,
        },
        {
            "templates": ("EMPTY_IMAGE_PATH", "TEMPLATE_IMAGE_PATH"),
            "images": ("IMAGE_PERSPECTIVE_PATH", "EMPTY_IMAGE_PATH"),
            "markups": (MarkupFactory(),),
            "expected_matches": 0,
        },
        {
            "templates": ("TEMPLATE_IMAGE_PATH",),
            "images": ("IMAGE_PERSPECTIVE_PATH", "EMPTY_IMAGE_PATH"),
            "markups": (MarkupFactory(),),
            "expected_matches": 1,
        },
        {
            "templates": ("TEMPLATE_IMAGE_PATH", "TEMPLATE_IMAGE_PATH"),
            "images": ("IMAGE_PERSPECTIVE_PATH",),
            "markups": (MarkupFactory(),),
            "expected_matches": 1,
        },
    ),
)
@pytest.mark.template_matcher
@pytest.mark.usefixtures("enable_ordering_template_matcher")
def test_match(template_matcher, image_config, config):
    document_images = [
        DocumentImageFactory.from_bytes(get_binary_file_content(image_config[image_name]))
        for image_name in config.get("images")
    ]
    template_images = [
        TemplateImageFactory.from_bytes(
            get_binary_file_content(image_config[template_name]),
            markups=config["markups"],
        )
        for template_name in config.get("templates")
    ]

    result = template_matcher.match(
        document_id=randint(1, 10), document_images=document_images, template_images=template_images
    )
    result = list(result)
    assert all(type(matched_image) == MatchedImage for matched_image in result)
    assert len(result) == config.get("expected_matches")
