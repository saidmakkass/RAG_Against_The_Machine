import pickle
from typing import Optional, List
from pathlib import Path

from .models import MinimalSource

USEFUL_SUFFIXES = {".py", ".md", ".txt"}


class Chunker:
    def __init__(
        self,
        max_chunk_size: Optional[int] = None,
        raw_path: Optional[Path] = None,
        processed_path: Optional[Path] = None,
    ) -> None:
        self.max_chunk_size = max_chunk_size
        self.raw_path = raw_path
        self.processed_path = processed_path

        self.chunks: List[MinimalSource] = []

    def __fixed_size_chunker(self, file_path: Path) -> List[MinimalSource]:
        current_first_index = 0
        current_last_index = 0
        chunks = []
        with open(file_path, "r") as file:
            try:
                while chunk := file.read(self.max_chunk_size):
                    current_last_index += len(chunk)
                    chunks.append(
                        MinimalSource(
                            file_path=file_path.as_posix(),
                            first_character_index=current_first_index,
                            last_character_index=current_last_index,
                        )
                    )
                    current_first_index = current_last_index + 1
            except UnicodeDecodeError:
                return []
        return chunks

    def __recursive_chunker(self, file_path: Path) -> List[MinimalSource]: ...
    def __ast_chunker(self, file_path: Path) -> List[MinimalSource]: ...

    def build(self):
        assert isinstance(self.raw_path, Path)
        try:
            if not self.raw_path.exists() and not self.raw_path.is_dir():
                raise RuntimeError(f"Failed to load data from {self.raw_path}")
            dirs = [self.raw_path]
            files = []
            while dirs:
                try:
                    for entry in dirs.pop().iterdir():
                        if entry.is_dir():
                            dirs.append(entry)
                        elif entry.is_file():
                            if entry.suffix.lower() in USEFUL_SUFFIXES:
                                files.append(entry)
                except OSError:
                    continue

        except OSError:
            raise RuntimeError(f"Failed to load data from {self.raw_path}")
        for file in files:
            self.chunks.extend(self.__fixed_size_chunker(file))

    def save(self):
        assert isinstance(self.processed_path, Path)
        pkl_path = self.processed_path / "chunks.pkl"
        try:
            with open(pkl_path, 'wb') as f:
                pickle.dump(self.chunks, f)
        except OSError:
            raise RuntimeError(f"Failed to save {pkl_path}")
        print("chunks saved")

    def load(self):
        assert isinstance(self.processed_path, Path)
        pkl_path = self.processed_path / "chunks.pkl"
        try:
            with open(pkl_path, 'rb') as f:
                self.chunks = pickle.load(f)
        except OSError:
            raise RuntimeError(f"Failed to load {pkl_path}")
        print("chunks loaded")
