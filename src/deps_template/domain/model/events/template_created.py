from dataclasses import dataclass

__all__ = ["TemplateCreated"]


@dataclass
class TemplateCreated:
    template_id: str
    tenant_id: str
    name: str
    language: str
    engine: str
