from deps_template.domain.exceptions import BaseTemplateException

__all__ = [
    "ProxyRequestError",
    "UnifierProxyRequestError",
    "ExtractionProxyRequestError",
    "OMRProxyRequestError",
    "OCRProxyRequestError",
]


class ProxyRequestError(BaseTemplateException):
    code = "proxy_request_error"


class UnifierProxyRequestError(ProxyRequestError):
    code = "unifier_proxy_request_error"


class ExtractionProxyRequestError(ProxyRequestError):
    code = "extraction_proxy_request_error"


class OMRProxyRequestError(ProxyRequestError):
    code = "omr_proxy_request_error"


class OCRProxyRequestError(ProxyRequestError):
    code = "ocr_proxy_request_error"
