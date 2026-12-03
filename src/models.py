import uuid

from typing import List
from pydantic import BaseModel, Field


class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int

    def __hash__(self) -> int:
        return hash(
            (
                self.file_path,
                self.first_character_index,
                self.last_character_index,
            )
        )

    @property
    def len(self) -> int:
        return self.last_character_index - self.first_character_index + 1

    @property
    def content(self) -> str:
        try:
            with open(self.file_path, "r") as f:
                f.seek(self.first_character_index)
                content = f.read(
                    self.last_character_index - self.first_character_index + 1,
                )
        except (OSError, UnicodeDecodeError):
            return ""
        return content


class UnansweredQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str


class AnsweredQuestion(UnansweredQuestion):
    sources: List[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    rag_questions: List[AnsweredQuestion | UnansweredQuestion]


class MinimalSearchResults(BaseModel):
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    answer: str


class StudentSearchResults(BaseModel):
    search_results: List[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    search_results: List[MinimalAnswer]
    k: int
