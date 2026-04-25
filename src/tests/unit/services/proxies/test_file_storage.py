from http import HTTPStatus

import pytest

from deps_template.extras.exceptions import FileStorageRequestError
from deps_template.infrastructure.services.proxies import FileStorageProxy

BASE_URL = "http://deps-file-storage:8004"
FILE_PATH = "babb88939bd6457c940fd57b664098ef.png"


@pytest.fixture
def requests_mock(requests_mock):
    requests_mock.register_uri("GET", f"{BASE_URL}/api/storage/v1/file/{FILE_PATH}", status_code=HTTPStatus.NOT_FOUND)

    yield requests_mock


def test_file_storage_proxy__not_found__exception(requests_mock):
    proxy = FileStorageProxy(BASE_URL)
    with pytest.raises(FileStorageRequestError):
        proxy.download_content(FILE_PATH)
