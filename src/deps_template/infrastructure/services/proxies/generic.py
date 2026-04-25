from requests import Response

from deps_template.extras.rest_client import AbstractRESTClient
from deps_template.extras.rest_client.deps_token_auth import DEPSTokenAuth
from deps_template.infrastructure.access_management import user
from deps_template.infrastructure.exceptions import ProxyRequestError

__all__ = ["GenericProxy"]


class GenericProxy(AbstractRESTClient):
    exception: type[ProxyRequestError]

    def _set_authentication(self) -> None:
        self._session.auth = DEPSTokenAuth(user)

    def _check_response(self, response: Response) -> None:
        if not response.ok:
            self._logger.error(
                "Response to %s with payload %s failed with error %s",
                response.url,
                response.request.__dict__,
                response.content,
            )

            raise self.exception(response.content)
