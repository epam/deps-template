from dataclasses import dataclass

__all__ = ["DeleteFiles"]


@dataclass
class DeleteFiles:
    file_paths: list[str]
