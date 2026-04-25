from enum import Enum

__all__ = ["DataTypeCode"]


class DataTypeCode(str, Enum):
    STRING = "string"
    CHECKMARK = "checkmark"
    ENUM = "enum"
    DATE = "date"
    LIST = "list"
    DICT = "dict"
    TABLE = "table"
