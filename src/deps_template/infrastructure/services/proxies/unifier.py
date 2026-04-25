from deps_unified_data import UnifiedData
from deps_unified_data.serializers import SerializedUnifiedData

from deps_template.infrastructure.exceptions import UnifierProxyRequestError

from .generic import GenericProxy

__all__ = ["UnifierProxy"]


class UnifierProxy(GenericProxy):
    def find_unified_data_by_document_id(self, document_id: int) -> UnifiedData:
        url = f"{self._base_url}/api/unifier/v1/unified_data/{document_id}"

        response = self._session.get(url, timeout=60, verify=False)
        if response.ok:
            return SerializedUnifiedData(**response.json()).to_model()

        raise UnifierProxyRequestError(response.content)
