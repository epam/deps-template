from dataclasses import dataclass

__all__ = ["PreprocessReferencePage", "PreprocessReferencePageReply"]


@dataclass
class PreprocessReferencePage:
    version_id: str
    reference_page_id: str
    blob_name: str


@dataclass
class PreprocessReferencePageReply:
    version_id: str
    reference_page_id: str
    preprocessed_blob_name: str
