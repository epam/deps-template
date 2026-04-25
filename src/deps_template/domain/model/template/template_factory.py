from typing import Optional

from ..events import ExtractorFieldsDuplicated, TemplateCreated
from ..shared import EntityId, TenantId
from .template import Template

__all__ = ["TemplateFactory"]


class TemplateFactory:
    @staticmethod
    def make(
        tenant_id: str,
        name: str,
        language: str,
        engine: str,
        description: Optional[str] = None,
        template_id: Optional[str] = None,
    ) -> Template:
        template_id_entity = EntityId(template_id)
        return Template(
            id_=template_id_entity,
            tenant_id=TenantId(tenant_id),
            name=name,
            language=language,
            engine=engine,
            description=description,
            events=[
                TemplateCreated(
                    template_id=template_id_entity(),
                    tenant_id=tenant_id,
                    name=name,
                    language=language,
                    engine=engine,
                )
            ],
        )

    @staticmethod
    def make_from(
        src_template_id: str,
        tenant_id: str,
        name: str,
        language: str,
        engine: str,
        description: Optional[str] = None,
        template_id: Optional[str] = None,
    ) -> Template:
        template_id_entity = EntityId(template_id)
        return Template(
            id_=template_id_entity,
            tenant_id=TenantId(tenant_id),
            name=name,
            language=language,
            engine=engine,
            description=description,
            events=[
                TemplateCreated(
                    template_id=template_id_entity(),
                    tenant_id=tenant_id,
                    name=name,
                    language=language,
                    engine=engine,
                ),
                ExtractorFieldsDuplicated(
                    source_document_type_code=src_template_id,
                    target_document_type_code=template_id_entity(),
                ),
            ],
        )
