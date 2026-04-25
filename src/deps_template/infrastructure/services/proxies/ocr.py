import json
from io import BytesIO
from typing import Any

from deps_unified_data import PositionalText

from deps_template.extras.entities import TextLineModel
from deps_template.infrastructure.exceptions import OCRProxyRequestError

from .generic import GenericProxy
from .serializers import PdfImageMetadata

__all__ = ["OCRProxy"]


class OCRProxy(GenericProxy):
    def __init__(self, base_url: str, timeout: int = 60, ssl_verify: bool = False) -> None:
        super().__init__(base_url)
        self._timeout = timeout
        self._verify = ssl_verify

    def extract_text(
        self,
        image: BytesIO,
        image_height: int,
        image_width: int,
        positional_text: tuple[PositionalText] | None = None,
        ocr_engine: str = "TESSERACT",
        language: str | None = "eng",
        engine_settings: dict[str, Any] | None = None,
    ) -> list[TextLineModel]:
        url = f"{self._base_url}/api/ocr/v2/extract-text"
        image.seek(0)
        files = dict[str, Any](
            {
                "file": image,
                "metadata": (
                    "metadata.json",
                    BytesIO(
                        bytes(
                            PdfImageMetadata.from_positional_text(
                                image_height=image_height,
                                image_width=image_width,
                                positional_text=positional_text,
                            ).model_dump_json(by_alias=True),
                            "UTF-8",
                        )
                    ),
                ),
            }
        )
        data = {
            "engine": ocr_engine,
            "language": language,
            "engine_settings": "{}" if engine_settings is None else json.dumps(engine_settings),
        }

        response = self._session.post(url, timeout=self._timeout, verify=self._verify, files=files, data=data)

        if response.ok:
            return [TextLineModel(**text_line) for text_line in response.json()]

        raise OCRProxyRequestError(response.content)
