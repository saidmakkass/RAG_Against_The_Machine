import pickle
from typing import Optional
from collections import defaultdict
from pathlib import Path
from tqdm import tqdm

from .tokenizer import tokenize_text
from .chunker import Chunker


class Index:
    def __init__(
        self,
        max_chunk_size: Optional[int] = None,
        raw_path: Optional[Path] = None,
        processed_path: Optional[Path] = None,
    ) -> None:
        self.max_chunk_size = max_chunk_size
        self.raw_path = raw_path
        self.processed_path = processed_path

        self.chunker = Chunker(
            self.max_chunk_size,
            self.raw_path,
            self.processed_path,
        )
        self.index = defaultdict(set)

    def build(self):
        self.chunker.build()
        for chunk in tqdm(self.chunker.chunks):
            tokens = tokenize_text(chunk.content)
            for token in tokens:
                self.index[token].add(chunk)

    def save(self):
        self.chunker.save()

        assert isinstance(self.processed_path, Path)
        pkl_path = self.processed_path / "index.pkl"
        try:
            with open(pkl_path, "wb") as f:
                pickle.dump(self.index, f)
        except OSError:
            raise RuntimeError(f"Failed to save {pkl_path}")
        print("index saved")

    def load(self):
        self.chunker.load()

        assert isinstance(self.processed_path, Path)
        pkl_path = self.processed_path / "index.pkl"
        try:
            with open(pkl_path, "rb") as f:
                self.index = pickle.load(f)
        except OSError:
            raise RuntimeError(f"Failed to load {pkl_path}")
        print("index loaded")

    def search(self, query): ...
