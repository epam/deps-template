from collections import defaultdict

from deps_template.domain.model import (
    Coordinates,
    DataTypeCode,
    ExtractedMarkup,
    MarkupExtraction,
)
from deps_template.infrastructure.services.proxies import FileStorageProxy

from .block import Block, BlockFactory
from .textract_client import TextractClient

__all__ = ["TextractMarkupExtraction"]

_Markup = dict[DataTypeCode, list[tuple[str, Coordinates]]]


class TextractMarkupExtraction(MarkupExtraction):
    def __init__(self, textract: TextractClient, file_storage: FileStorageProxy) -> None:
        self._textract = textract
        self._file_storage = file_storage

    def extract_markups(self, blob_names: list[str]) -> ExtractedMarkup:
        markup = {}
        for blob_name in blob_names:
            blob = self._file_storage.download_content(blob_name)
            markup[blob_name] = self._extract_blob_markup(blob)
        return markup

    def _extract_blob_markup(self, blob: bytes) -> _Markup:
        blocks = self._textract.get_analyze_document_response(blob)
        return self._convert_blocks(BlockFactory.make(blocks))

    def _convert_blocks(self, blocks: list[Block]) -> _Markup:
        fields: _Markup = defaultdict(list)
        for block in blocks:
            if block.is_key:
                self._save_markup(block, fields)
        return dict(fields)

    def _save_markup(self, block: Block, fields: _Markup) -> None:
        for field_type, markup in block.markup.items():
            fields[field_type].extend(markup)
