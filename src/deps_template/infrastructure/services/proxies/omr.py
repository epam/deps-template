from io import BytesIO

from deps_template.extras.entities import OMRBoxModel, OMRDataModel
from deps_template.infrastructure.exceptions import OMRProxyRequestError

from .generic import GenericProxy

__all__ = ["OMRProxy"]


class OMRProxy(GenericProxy):
    def classify_from_file(self, image: BytesIO) -> OMRDataModel:
        url = f"{self._base_url}/api/omr/v1/classify"
        files = {"file": image}

        response = self._session.post(url, timeout=60, verify=False, files=files)

        if response.ok:
            box = response.json()
            return OMRDataModel(
                label=box["label"],
                value=box["value"],
                confidence=box["probability"],
                coordinates=OMRBoxModel(
                    x=box["x"],
                    y=box["y"],
                    w=box["w"],
                    h=box["h"],
                ),
            )

        raise OMRProxyRequestError(response.content)
