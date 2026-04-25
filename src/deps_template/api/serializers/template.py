import datetime as dt
from typing import Optional

from pydantic import Field

from deps_template.domain.model import Template

from .configured_base_serializer import ConfiguredBaseSerializer

__all__ = ["CreateTemplateRequest", "CreateTemplateResponse", "CreateTemplateFromRequest", "GetTemplateResponse"]


class CreateTemplateRequest(ConfiguredBaseSerializer):
    name: str
    language: str
    engine: str
    template_id: str = Field(alias="templateId")
    group_id: Optional[str] = Field(None, alias="groupId")
    description: Optional[str] = Field(None, max_length=100)


class CreateTemplateResponse(ConfiguredBaseSerializer):
    template_id: str = Field(alias="templateId")

    @classmethod
    def from_model(cls, template: Template) -> "CreateTemplateResponse":
        return cls(template_id=template.id())


class CreateTemplateFromRequest(ConfiguredBaseSerializer):
    name: str
    language: str
    engine: str
    src_template_id: str = Field(alias="copyFrom")
    group_id: Optional[str] = Field(None, alias="groupId")
    template_id: Optional[str] = Field(None, alias="templateId")
    description: Optional[str] = Field(None, max_length=100)


class GetTemplateResponse(ConfiguredBaseSerializer):
    id: str
    name: str
    language: str
    engine: str
    description: Optional[str]
    created_at: dt.datetime = Field(alias="createdAt")
    group_id: Optional[str] = Field(None, alias="groupId")

    @classmethod
    def from_model(cls, template: Template) -> "GetTemplateResponse":
        return cls(
            id=template.id(),
            name=template.name,
            language=template.language,
            engine=template.engine,
            created_at=template.created_at,
            description=template.description,
            group_id=template.group_id() if template.group_id else None,
        )
