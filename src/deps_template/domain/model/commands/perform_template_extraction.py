from dataclasses import dataclass
from typing import Optional

from deps_message_flow.commands.common import Command

__all__ = ["PerformTemplateExtraction", "PerformExtractionStepReply"]


@dataclass
class PerformTemplateExtraction(Command):
    template_id: str
    tenant_id: str
    document_id: int
    version_id: Optional[str] = None
    language: Optional[str] = None
    engine: Optional[str] = None


@dataclass
class PerformExtractionStepReply(Command):
    error_type: Optional[str]
    error_message: Optional[str]
