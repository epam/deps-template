from .base import AlreadyExistsError, NotFoundError

__all__ = ["GroupNotFoundError", "GroupAlreadyExistsError"]


class GroupNotFoundError(NotFoundError):
    code = "group_not_found"

    def __init__(self, group_id: str):
        super().__init__(f"Group with id: `{group_id}` not found")


class GroupAlreadyExistsError(AlreadyExistsError):
    code = "group_already_exists"

    def __init__(self, group_id: str):
        super().__init__(f"Group with id: `{group_id}` already exists")
