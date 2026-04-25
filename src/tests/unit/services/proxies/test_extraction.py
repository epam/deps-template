from http import HTTPStatus

import pytest
from deps_extracted_data import ExtractedDataFactory

from deps_template.infrastructure.exceptions import ExtractionProxyRequestError
from deps_template.infrastructure.services.proxies import ExtractionProxy

BASE_URL = "http://deps-extraction:8000"
DOCUMENT_ID = 1


@pytest.fixture
def requests_mock(requests_mock):
    requests_mock.register_uri(
        "PUT", f"{BASE_URL}/api/extraction/v1/extracted-data/{DOCUMENT_ID}", status_code=HTTPStatus.NOT_FOUND
    )

    yield requests_mock


def test_extraction_proxy__not_found__exception(requests_mock):
    proxy = ExtractionProxy(BASE_URL)
    extracted_data = ExtractedDataFactory.make_extracted_data(DOCUMENT_ID)
    with pytest.raises(ExtractionProxyRequestError):
        proxy.save_extracted_data(DOCUMENT_ID, extracted_data)
