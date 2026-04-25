from http import HTTPStatus
from io import BytesIO

import pytest

from deps_template.infrastructure.exceptions import OMRProxyRequestError
from deps_template.infrastructure.services.proxies import OMRProxy

BASE_URL = "http://deps-omr-api:8000"
IMAGE = BytesIO(b"")


@pytest.fixture
def requests_mock(requests_mock):
    requests_mock.register_uri("POST", f"{BASE_URL}/api/omr/v1/classify", status_code=HTTPStatus.NOT_FOUND)

    yield requests_mock


def test_omr_proxy__not_found__exception(requests_mock):
    proxy = OMRProxy(BASE_URL)
    with pytest.raises(OMRProxyRequestError):
        proxy.classify_from_file(IMAGE)
