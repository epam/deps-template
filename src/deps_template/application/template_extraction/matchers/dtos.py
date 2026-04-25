from dataclasses import dataclass
from typing import Any


@dataclass
class KeyPointsObject:
    key_points: list[Any]
    descriptors: list[Any]
