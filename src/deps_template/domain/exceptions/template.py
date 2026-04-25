from .base import NotFoundError

__all__ = ["TemplateNotFoundError"]


class TemplateNotFoundError(NotFoundError):
    code = "template_not_found"

    def __init__(self, id_):
        super().__init__(f"Template with id: `{id_}` not found")
