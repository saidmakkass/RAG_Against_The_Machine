import fire
import sys
import json

from pydantic import ValidationError
from pathlib import Path

from .index import Index
from .models import RagDataset, MinimalSearchResults, StudentSearchResults


class CLI:
    def index(
        self,
        max_chunk_size: int = 2000,
        raw_path: str = "data/raw/",
        processed_path: str = "data/processed/",
    ):
        index = Index(
            processed_path,
            raw_path,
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
        index = Index(processed_path)
        index.load()
        chunks = index.search(query, k)
        return MinimalSearchResults(
            question_id="",
            question=query,
            retrieved_sources=chunks,
        )

    def search_dataset(
        self,
        dataset_path: str,
        k: int,
        save_directory: str,
        processed_path: str = "data/processed/",
    ):
        dataset_file = Path(dataset_path)
        save_dir_path = Path(save_directory)
        if not dataset_file.exists() or not dataset_file.is_file():
            raise RuntimeError(f"Failed to load {dataset_path}")
        if k <= 0:
            raise RuntimeError(f"Invalid Value for --k {k}")
        try:
            dataset = RagDataset.model_validate_json(dataset_file.read_bytes())
        except (OSError, json.JSONDecodeError, ValidationError):
            raise RuntimeError(f"Failed to load dataset {dataset_path}")
        try:
            save_dir_path.mkdir(parents=True, exist_ok=True)
        except OSError:
            raise RuntimeError(
                f"Failed to create save directory {save_directory}"
            )
        index = Index(processed_path)
        index.load()
        results: list[MinimalSearchResults] = list()
        for question in dataset.rag_questions:
            result = MinimalSearchResults(
                question_id=question.question_id,
                question=question.question,
                retrieved_sources=index.search(question.question, k),
            )
            results.append(result)
        output = StudentSearchResults(search_results=results, k=k)
        output_file = save_dir_path / f"{dataset_file.stem}.json"
        try:
            output_file.write_text(output.model_dump_json(indent=2))
        except OSError:
            raise RuntimeError(f"Failed to save {output_file}")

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
