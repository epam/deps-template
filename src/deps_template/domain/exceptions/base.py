__all__ = ["BaseTemplateException", "IllegalArgument", "NotFoundError", "AlreadyExistsError", "BusinessException"]


class BaseTemplateException(Exception):
    code = "template_exception"


class BusinessException(BaseTemplateException):
    code = "business_exception"


class IllegalArgument(BaseTemplateException):
    code = "illegal_argument"


class NotFoundError(BusinessException):
    code = "not_found_error"


class AlreadyExistsError(BusinessException):
    code = "already_exists_error"
