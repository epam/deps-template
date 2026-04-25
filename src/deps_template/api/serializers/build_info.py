from pydantic import Field

from .configured_base_serializer import ConfiguredBaseSerializer

__all__ = ["BuildInfoModel"]


class BuildInfoModel(ConfiguredBaseSerializer):
    build_tag: str = Field(default="", alias="buildTag")
    build_date: str = Field(default="", alias="buildDate")
    commit_hash: str = Field(default="", alias="commitHash")
