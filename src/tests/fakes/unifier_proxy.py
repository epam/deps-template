import json

from deps_unified_data import UnifiedData
from deps_unified_data.serializers import SerializedUnifiedData

from deps_template.domain.exceptions import UnifiedDataNotFoundError

__all__ = ["FakeUnifierProxy"]


class FakeUnifierProxy:
    PATH_TO_STORAGE = "tests/files/storage/unified_data"

    def find_unified_data_by_document_id(self, document_id: int) -> UnifiedData:
        file_path = f"{self.PATH_TO_STORAGE}/{document_id}.json"

        try:
            with open(file_path, "rt") as file:
                return SerializedUnifiedData(**json.load(file)).to_model()

        except FileNotFoundError:
            raise UnifiedDataNotFoundError(document_id)
