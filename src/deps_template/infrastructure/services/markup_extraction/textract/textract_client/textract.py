import logging
from typing import Optional

import boto3
from botocore.exceptions import ClientError

from deps_template.infrastructure.exceptions import ProxyRequestError

from .types import BlockDict

__all__ = ["TextractClient"]


logger = logging.getLogger("textract-client")


class TextractClient:
    def __init__(self, aws_region_name: str, aws_access_key_id: str, aws_secret_access_key: str) -> None:
        self._client = None
        self._aws_region_name = aws_region_name
        self._aws_access_key_id = aws_access_key_id
        self._aws_secret_access_key = aws_secret_access_key

    @property
    def client(self):
        if self._client is None:
            self._client = boto3.client(
                "textract",
                region_name=self._aws_region_name,
                aws_access_key_id=self._aws_access_key_id,
                aws_secret_access_key=self._aws_secret_access_key,
            )
        return self._client

    def get_analyze_document_response(
        self,
        img: bytes,
        *,
        feature_types: Optional[list[str]] = None,
    ) -> list[BlockDict]:
        try:
            return self.client.analyze_document(
                Document={"Bytes": img},
                FeatureTypes=feature_types if feature_types else ["FORMS"],
            ).get("Blocks", [])
        except ClientError as err:
            logger.error("Request to textract failed with status %d", err["ResponseMetadata"]["HTTPStatusCode"])
            raise ProxyRequestError(err["Error"]["Message"])
