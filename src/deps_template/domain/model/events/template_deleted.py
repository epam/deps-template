from dataclasses import dataclass

__all__ = ["TemplateDeleted"]


@dataclass
class TemplateDeleted:
    template_id: str
    tenant_id: str
