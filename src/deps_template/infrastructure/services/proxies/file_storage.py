from deps_template.extras.exceptions import FileStorageRequestError

from .generic import GenericProxy

__all__ = ["FileStorageProxy"]


class FileStorageProxy(GenericProxy):
    SERVICE_PREFIX = "api/storage/v1/file"

    def download_content(self, file_path: str) -> bytes:
        response = self._session.get(
            self._get_url(file_path),
            timeout=60,
            verify=False,
        )
        if response.ok:
            return response.content

        raise FileStorageRequestError(response.content)

    def _get_url(self, file_path: str) -> str:
        return "/".join((self._base_url, self.SERVICE_PREFIX, file_path)).rstrip("/")
