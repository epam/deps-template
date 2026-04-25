from random import randint
from typing import Any

import pytest

from deps_template.application import FirstConcurrenceMatcher
from deps_template.application.template_extraction.model import MatchedImage
from tests.factories import DocumentImageFactory, TemplateImageFactory
from tests.shared import get_binary_file_content


@pytest.mark.template_matcher
def test_first_concurrence_matcher__default__selected(template_matcher):
    assert isinstance(template_matcher, FirstConcurrenceMatcher)


@pytest.mark.parametrize(
    "config",
    (
        {
            "templates": ("TEMPLATE_IMAGE_PATH",),
            "images": ("TEST_IMAGE_PATH", "EMPTY_IMAGE_PATH"),
            "multiple": False,
            "expected_matches": 1,
        },
        {
            "templates": ("TEMPLATE_IMAGE_PATH", "EMPTY_IMAGE_PATH"),
            "images": ("TEST_IMAGE_PATH", "EMPTY_IMAGE_PATH"),
            "multiple": False,
            "expected_matches": 1,
        },
        {
            "templates": ("TEMPLATE_IMAGE_PATH", "EMPTY_IMAGE_PATH"),
            "images": ("TEST_IMAGE_PATH", "EMPTY_IMAGE_PATH", "IMAGE_ROTATED_PATH"),
            "multiple": False,
            "expected_matches": 1,
        },
    ),
)
@pytest.mark.template_matcher
def test_match(template_matcher, image_config: dict[str, Any], config: dict[str, Any]):
    document_images = [
        DocumentImageFactory.from_bytes(get_binary_file_content(image_config[image_name]))
        for image_name in config.get("images")
    ]
    template_images = [
        TemplateImageFactory.from_bytes(get_binary_file_content(image_config[template_name]))
        for template_name in config.get("templates")
    ]

    result = template_matcher.match(
        document_id=randint(1, 10), document_images=document_images, template_images=template_images
    )
    result = list(result)
    assert all(type(matched_image) == MatchedImage for matched_image in result)
    assert len(result) == config.get("expected_matches")
