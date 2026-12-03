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
        raw_path: Path,
        processed_path: Path,
        max_chunk_size: Optional[int] = None,
    ) -> None:
        self.raw_path = raw_path
        self.processed_path = processed_path
        self.max_chunk_size = max_chunk_size

        self.chunker = Chunker(
            self.raw_path,
            self.processed_path,
            self.max_chunk_size,
        )
        self.index = defaultdict(set)

    def build(self):
        self.chunker.build()
        for chunk in tqdm(self.chunker.chunks, "Indexing"):
            tokens = tokenize_text(chunk.content)
            for token in tokens:
                self.index[token].add(chunk)

    def save(self):
        self.chunker.save()

        pkl_path = self.processed_path / "index.pkl"
        try:
            with open(pkl_path, "wb") as f:
                pickle.dump(self.index, f)
        except OSError:
            raise RuntimeError(f"Failed to save {pkl_path}")
        print("index saved")

    def load(self):
        self.chunker.load()

        pkl_path = self.processed_path / "index.pkl"
        try:
            with open(pkl_path, "rb") as f:
                self.index = pickle.load(f)
        except OSError:
            raise RuntimeError(f"Failed to load {pkl_path}")
        print("index loaded")

    def search(self, query: str, k: int):
        q_tokens = tokenize_text(query)
        for token in q_tokens:
            print(self.index.get(token))
