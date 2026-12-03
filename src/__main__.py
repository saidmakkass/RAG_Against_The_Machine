import fire
import sys
from pathlib import Path

from .index import Index


class CLI:
    def index(
        self,
        max_chunk_size: int = 2000,
        raw_path: str = "data/raw/",
        processed_path: str = "data/processed/",
    ):
        if not 0 < max_chunk_size <= 2000:
            raise RuntimeError(f'Invalid max_chunk_size: "{max_chunk_size}"')
        raw = Path(raw_path)
        if not raw.exists() or not raw.is_dir():
            raise RuntimeError(f'Failed to read from: "{raw}"')
        processed = Path(processed_path)
        try:
            processed.mkdir(parents=True, exist_ok=True)
        except OSError:
            raise RuntimeError(f'Failed to create directory: "{processed}"')

        index = Index(
            raw,
            processed,
            max_chunk_size,
        )
        index.build()
        index.save()

    def search(
        self,
        query: str,
        k: int = 5,
        raw_path: str = "data/raw/",
        processed_path: str = "data/processed/",
    ):
        raw = Path(raw_path)
        processed = Path(processed_path)
        if not processed.exists() or not processed.is_dir():
            raise RuntimeError(
                f"Failed to load processed data from {processed_path}"
            )
        index = Index(
            raw,
            processed,
        )
        index.load()
        chunks = index.search(query, k)
        print(chunks)

    def answer(self, query: str, k: int = 5): ...

    def answer_dataset(
        self,
        student_search_results_path: str = "",
        save_directory: str = "",
    ): ...

    def evaluate(
        self,
        student_search_results_path: str = "",
        dataset_path: str = "",
    ): ...


if __name__ == "__main__":
    try:
        fire.Fire(CLI)
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
