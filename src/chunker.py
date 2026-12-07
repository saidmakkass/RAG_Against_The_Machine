import pickle
from tqdm import tqdm
from typing import Optional, List
from pathlib import Path

from .models import MinimalSource

USEFUL_SUFFIXES = {".py", ".md", ".txt"}
OVERLAP_PERCENTAGE = 0.2


class Chunker:
    def __init__(
        self,
        processed_path: Path,
        raw_path: Optional[Path] = None,
        max_chunk_size: Optional[int] = None,
    ) -> None:
        self.max_chunk_size = max_chunk_size
        self.raw_path = raw_path
        self.processed_path = processed_path

        self.chunks: List[MinimalSource] = []

    def __fixed_size_chunker(self, file_path: Path) -> List[MinimalSource]:
        assert isinstance(self.max_chunk_size, int)
        overlap_size = round(OVERLAP_PERCENTAGE * self.max_chunk_size)
        step = self.max_chunk_size - overlap_size

        try:
            text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return []

        chunks: List[MinimalSource] = []
        n = len(text)
        start = 0
        while start < n:
            end = min(start + self.max_chunk_size, n) - 1
            chunks.append(
                MinimalSource(
                    file_path=file_path.as_posix(),
                    first_character_index=start,
                    last_character_index=end,
                )
            )
            if end == n - 1:
                break
            start += step
        return chunks

    def __recursive_chunker(self, file_path: Path) -> List[MinimalSource]: ...
    def __ast_chunker(self, file_path: Path) -> List[MinimalSource]: ...

    def build(self):
        assert isinstance(self.raw_path, Path)
        assert isinstance(self.max_chunk_size, int)
        try:
            if not self.raw_path.exists() or not self.raw_path.is_dir():
                raise RuntimeError(f"Failed to load data from {self.raw_path}")
            dirs = [self.raw_path]
            files: List[Path] = []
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
        for file in tqdm(files, "Chunking"):
            match file.suffix:
                case ".md" | ".txt" | ".py":
                    chunks = self.__fixed_size_chunker(file)
                # case ".py":
                #     chunks = self.__ast_chunker(file)
                case _:
                    chunks = []
            self.chunks.extend(chunks)
        assert isinstance(self.max_chunk_size, int)
        for chunk in tqdm(self.chunks, "Verifying Chunks"):
            if chunk.len > self.max_chunk_size:
                raise RuntimeError("Invalid Chunk Size Detected")

    def save(self):
        pkl_path = self.processed_path / "chunks.pkl"
        try:
            with open(pkl_path, "wb") as f:
                pickle.dump(self.chunks, f)
        except OSError:
            raise RuntimeError(f"Failed to save {pkl_path}")
        print("chunks saved")

    def load(self):
        pkl_path = self.processed_path / "chunks.pkl"
        try:
            with open(pkl_path, "rb") as f:
                self.chunks = pickle.load(f)
        except OSError:
            raise RuntimeError(f"Failed to load {pkl_path}")
        print("chunks loaded")
