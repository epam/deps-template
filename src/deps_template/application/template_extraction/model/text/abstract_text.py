from abc import ABC, abstractmethod
from dataclasses import dataclass
from operator import attrgetter
from statistics import mean
from typing import Any, Iterable

from deps_template.domain.model import Coordinate

from .word import ImageWord


@dataclass(frozen=True)  # type: ignore
class Text(ABC):
    content: str
    confidence: float

    @classmethod
    def build_from(cls, text_lines: Iterable[Any], coordinate: Coordinate) -> "Text":
        intersected_words: list[ImageWord] = [
            word for word in cls._extract_words(text_lines) if cls._is_intersected_by_coordinate(coordinate, word)
        ]

        return cls._compose_text(intersected_words)

    @classmethod
    @abstractmethod
    def _extract_words(cls, text_lines: Iterable[Any]) -> Iterable[ImageWord]:
        pass

    @classmethod
    def _compose_text(cls, words: list[ImageWord]) -> "Text":
        lines = []

        word_set = words.copy()
        mean_confidence = mean(w.confidence for w in words) if words else 0.0

        while word_set:
            top_word = min(word_set, key=attrgetter("y_center"))

            intersected_words = [word for word in word_set if cls._is_intersected_by_y(top_word, word)]
            intersected_words = sorted(intersected_words, key=attrgetter("x_center"))

            line = " ".join([word.content.strip() for word in intersected_words])

            lines.append(line)

            for word in intersected_words:
                word_set.remove(word)

        text = "\n".join(lines)

        return cls(content=text, confidence=mean_confidence)

    @staticmethod
    def _is_intersected_by_y(top_word: ImageWord, word: ImageWord, threshold: float = 0.6) -> bool:
        outer_inter = min(top_word.h, word.h)
        inner_inter = max(0.0, min(top_word.y_max, word.y_max) - max(top_word.y, word.y))

        if outer_inter == 0:
            return False

        intersect_ratio = inner_inter / outer_inter

        return intersect_ratio >= threshold

    @staticmethod
    def _is_intersected_by_coordinate(coordinate: Coordinate, word: ImageWord, threshold: float = 0.6) -> bool:
        outer_inter = min(coordinate.h * coordinate.w, word.h * word.w)

        x_inter = max(0.0, min(coordinate.x_max, word.x_max) - max(coordinate.x, word.x))
        y_inter = max(0.0, min(coordinate.y_max, word.y_max) - max(coordinate.y, word.y))
        inner_inter = x_inter * y_inter

        if outer_inter == 0:
            return False

        intersect_ratio = inner_inter / outer_inter

        return intersect_ratio >= threshold
