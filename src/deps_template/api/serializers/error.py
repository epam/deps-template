from .configured_base_serializer import ConfiguredBaseSerializer

__all__ = ["ErrorModel"]


class ErrorModel(ConfiguredBaseSerializer):
    code: str
    message: str
