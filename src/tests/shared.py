def get_binary_file_content(file_path: str) -> bytes:
    with open(file_path, "rb") as f:
        return f.read()
