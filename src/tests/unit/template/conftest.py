import os

import pytest
from deps_extracted_data.model import ExtractedDataFactory

from deps_template.application import FirstConcurrenceMatcher
from deps_template.application.template_extraction.extraction_manager import (
    TemplateExtractionManager,
)
from deps_template.application.template_extraction.extractors import (
    StringFieldExtractor,
)
from deps_template.application.template_extraction.template_extractor import (
    TemplateExtractor,
)
from deps_template.domain.model import DataTypeCode, EntityId, TemplateFactory
from tests.factories import MarkupFactory, ReferencePageFactory, VersionFactory
from tests.fakes import (
    FakeCheckMarkExtractor,
    FakeDateExtractor,
    FakeFileStorage,
    FakeStringExtractor,
)


@pytest.fixture
def template_id():
    yield "template_id"


@pytest.fixture
def version_id():
    yield "version_id"


@pytest.fixture(
    params=[
        (1, "02fd514c28164a01ab21c2378f048cce/preview/0.png"),
        (2, "02fd514c28164a01ab21c2378f048cce/preview/3.png"),
    ],
    scope="function",
)
def document_info(request):
    yield request.param


@pytest.fixture
def create_data_for_template(
    fake_template_repository, fake_version_repository, template_id, version_id, document_info, this_user
):
    template = TemplateFactory.make(
        tenant_id=this_user["organisation"],
        template_id=template_id,
        name="name",
        language="language",
        engine="TESSERACT",
    )

    markups = [
        MarkupFactory(
            type_=DataTypeCode.STRING,
        )
        for _ in range(10)
    ]

    reference_pages = [
        ReferencePageFactory(
            blob_name=document_info[1],
            markups=markups,
        )
    ]

    version = VersionFactory(
        id_=EntityId(version_id),
        template_id=template.id,
        reference_pages=reference_pages,
    )
    fake_template_repository.save(template)
    fake_version_repository.save(version)


@pytest.fixture
def template(
    fake_unifier_proxy, ocr_proxy_mock, fake_template_repository, fake_version_repository, create_data_for_template
):
    matcher = FirstConcurrenceMatcher()
    extraction_manager = TemplateExtractionManager(
        default_extractors=[StringFieldExtractor()], ocr_proxy=ocr_proxy_mock
    )

    template = TemplateExtractor(
        file_storage=FakeFileStorage(),
        unifier_proxy=fake_unifier_proxy,
        template_repository=fake_template_repository,
        version_repository=fake_version_repository,
        matcher=matcher,
        extractor=extraction_manager,
    )

    return template


@pytest.fixture
def empty_extracted_data():
    return ExtractedDataFactory.make_extracted_data(1)


@pytest.fixture
def image_config():
    yield {
        "EMPTY_IMAGE_PATH": os.path.join("tests", "files", "empty_image.jpg"),
        "TEST_IMAGE_PATH": os.path.join("tests", "files", "passport_image.jpg"),
        "TEMPLATE_IMAGE_PATH": os.path.join("tests", "files", "template.png"),
        "IMAGE_ROTATED_PATH": os.path.join("tests", "files", "image_rotated.png"),
        "IMAGE_PERSPECTIVE_PATH": os.path.join("tests", "files", "image_perspective.png"),
    }


@pytest.fixture
def template_image_content(image_config):
    with open(image_config["TEMPLATE_IMAGE_PATH"], "rb") as file:
        yield file.read()


@pytest.fixture
def extraction_manager(ocr_proxy_mock):
    manager = TemplateExtractionManager(
        default_extractors=[FakeStringExtractor(), FakeCheckMarkExtractor(), FakeDateExtractor()],
        ocr_proxy=ocr_proxy_mock,
    )
    yield manager
