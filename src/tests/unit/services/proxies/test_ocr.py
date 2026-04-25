from http import HTTPStatus
from io import BytesIO

import pytest

from deps_template.infrastructure.exceptions import OCRProxyRequestError
from deps_template.infrastructure.services.proxies import OCRProxy

BASE_URL = "http://deps-ocr:8000"
IMAGE = BytesIO(b"")


@pytest.fixture
def requests_mock(requests_mock):
    requests_mock.register_uri("POST", f"{BASE_URL}/api/ocr/v2/extract-text", status_code=HTTPStatus.NOT_FOUND)

    yield requests_mock


def test_ocr_proxy__not_found__exception(requests_mock):
    proxy = OCRProxy(BASE_URL)
    with pytest.raises(OCRProxyRequestError):
        proxy.extract_text(IMAGE, image_height=10, image_width=10)
