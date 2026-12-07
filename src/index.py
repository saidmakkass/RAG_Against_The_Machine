import pickle
from typing import Optional, List
from collections import defaultdict
from pathlib import Path
from tqdm import tqdm

from .tokenizer import tokenize_text
from .chunker import Chunker
from .ranking import bm25, tf_idf
from .models import MinimalSource


class Index:
    def __init__(
        self,
        processed_path: str,
        raw_path: Optional[str] = None,
        max_chunk_size: Optional[int] = None,
    ) -> None:
        self.max_chunk_size = None
        self.raw_path = None
        if max_chunk_size is not None and not 100 <= max_chunk_size <= 2000:
            raise RuntimeError(
                f'Invalid max_chunk_size: "{max_chunk_size}" '
                "(must be between 100 and 2000).",
            )
        self.max_chunk_size = max_chunk_size
        if raw_path is not None:
            self.raw_path = Path(raw_path)
            if not self.raw_path.exists() or not self.raw_path.is_dir():
                raise RuntimeError(f'Failed to read from: "{self.raw_path}"')
        processed = Path(processed_path)
        try:
            processed.mkdir(parents=True, exist_ok=True)
        except OSError:
            raise RuntimeError(
                f'Failed to create directory: "{processed_path}"'
            )
        self.processed_path = processed

        self.index: dict[str, list] = defaultdict(list)

    def build(self):
        assert isinstance(self.raw_path, Path)
        assert isinstance(self.max_chunk_size, int)
        self.chunker = Chunker(
            self.processed_path,
            self.raw_path,
            self.max_chunk_size,
        )
        self.chunker.build()
        documents = {
            chunk: tokenize_text(chunk.content)
            for chunk in tqdm(self.chunker.chunks, "Tokenizing")
        }
        for chunk, tokens in tqdm(documents.items(), "Indexing"):
            for token in set(tokens):
                self.index[token].append([chunk, 0.0])
        avgdl = sum(len(tokens) for tokens in documents.values()) / len(
            documents
        )
        for token, doc_set in tqdm(self.index.items(), "Ranking"):
            for doc in doc_set:
                doc[1] = bm25(
                    token,
                    documents[doc[0]],
                    len(documents),
                    len(doc_set),
                    avgdl
                )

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
        self.chunker = Chunker(self.processed_path)
        self.chunker.load()

        pkl_path = self.processed_path / "index.pkl"
        try:
            with open(pkl_path, "rb") as f:
                self.index = pickle.load(f)
        except OSError:
            raise RuntimeError(f"Failed to load {pkl_path}")
        print("index loaded")

    def search(self, query: str, k: int) -> List[MinimalSource]:
        docs = defaultdict(float)
        q_tokens = tokenize_text(query)
        for token in q_tokens:
            doc_set = self.index[token]
            for doc, rank in doc_set:
                docs[doc] += rank
        results = sorted(docs, key=lambda x: docs[x], reverse=True)[:k]
        return results
