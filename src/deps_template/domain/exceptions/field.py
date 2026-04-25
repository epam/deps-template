from .base import AlreadyExistsError, NotFoundError

__all__ = ["FieldNotFoundError", "FieldAlreadyExistsError"]


class FieldNotFoundError(NotFoundError):
    code = "field_not_found"

    def __init__(self, id_):
        super().__init__(f"Field with id: `{id_}` not found")


class FieldAlreadyExistsError(AlreadyExistsError):
    code = "field_already_exists"
