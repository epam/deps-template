import datetime as dt
from typing import Optional

from pydantic import Field

from deps_template.domain.model import ReferencePage, Version

from .configured_base_serializer import ConfiguredBaseSerializer
from .markup import GetMarkupResponse

__all__ = ["GetReferencePageResponse", "GetVersionResponse", "RenameVersionRequest"]


class GetReferencePageResponse(ConfiguredBaseSerializer):
    id: str
    blob_name: str = Field(alias="blobName")
    markups: list[GetMarkupResponse] = Field(default_factory=list)

    @classmethod
    def from_model(cls, page: ReferencePage) -> "GetReferencePageResponse":
        return cls(
            id=page.id(),
            blob_name=page.blob_name,
            markups=[GetMarkupResponse.from_model(markup) for markup in page.markups.values()],
        )


class GetVersionResponse(ConfiguredBaseSerializer):
    id: str
    name: str
    created_at: dt.datetime = Field(alias="createdAt")
    template_id: str = Field(alias="templateId")
    original_files: list[str] = Field(alias="originalFiles", default_factory=list)
    reference_pages: list[GetReferencePageResponse] = Field(alias="referencePages", default_factory=list)
    description: Optional[str] = None

    @classmethod
    def from_model(cls, version: Version) -> "GetVersionResponse":
        return cls(
            id=version.id(),
            template_id=version.template_id(),
            name=version.name,
            created_at=version.created_at,
            original_files=version.original_files,
            reference_pages=[GetReferencePageResponse.from_model(page) for page in version.reference_pages.values()],
        )


class RenameVersionRequest(ConfiguredBaseSerializer):
    name: str = Field(..., max_length=150)
