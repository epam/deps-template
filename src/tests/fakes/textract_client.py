from typing import Any

from tests.data.textract_samples import TEXTRACT_RESPONSE

__all__ = ["FakeTextractClient"]


class FakeTextractClient:
    def get_analyze_document_response(self, img: bytes, *, feature_types=["FORMS"]):
        return TEXTRACT_RESPONSE["Blocks"]
