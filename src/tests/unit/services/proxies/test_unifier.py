from http import HTTPStatus

import pytest

from deps_template.infrastructure.exceptions import UnifierProxyRequestError
from deps_template.infrastructure.services.proxies import UnifierProxy

BASE_URL = "http://deps-unifier:8000"
DOCUMENT_ID = 1


@pytest.fixture
def requests_mock(requests_mock):
    requests_mock.register_uri(
        "GET",
        f"{BASE_URL}/api/unifier/v1/unified_data/{DOCUMENT_ID}",
        status_code=HTTPStatus.NOT_FOUND,
    )

    yield requests_mock


def test_unifier_proxy__not_found__exception(requests_mock):
    proxy = UnifierProxy(BASE_URL)
    with pytest.raises(UnifierProxyRequestError):
        proxy.find_unified_data_by_document_id(DOCUMENT_ID)
