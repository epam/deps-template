from dataclasses import dataclass

from deps_message_flow.events.common import DomainEvent

__all__ = ["ExtractorFieldDeleted", "ExtractorFieldsDuplicated"]


@dataclass
class ExtractorFieldDeleted(DomainEvent):
    code: str
    document_type_code: str
    extractor_type: str


@dataclass
class ExtractorFieldsDuplicated(DomainEvent):
    source_document_type_code: str
    target_document_type_code: str
