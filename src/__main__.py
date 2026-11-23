import fire


class CLI:

    def index(self, max_chunk_size: int = 500): ...

    def search(self, query: str, k: int = 5): ...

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
    fire.Fire(CLI)
