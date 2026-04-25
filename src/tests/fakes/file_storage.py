import os

__all__ = ["FakeFileStorage"]


class FakeFileStorage:
    PATH_TO_STORAGE = "tests/files/storage"

    def download_content(self, file_path: str, *args) -> bytes:
        with open(os.path.join(self.PATH_TO_STORAGE, file_path), "rb") as file:
            return file.read()
