import http

from deps_template.domain.exceptions import BaseTemplateException


class AuthError(BaseTemplateException):
    code = "authentication_error"

    def __init__(self, detail: str, status_code: int = http.HTTPStatus.UNAUTHORIZED):
        super().__init__(detail)
        self.status_code = status_code
