from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from backend.core.config import TopK

QuestionText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class QuestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: QuestionText
    top_k: TopK | None = None


class Chunk(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    section: str
    path: str
    text: str


class RetrievedChunk(Chunk):
    score: float


class Retrieval(BaseModel):
    chunks: list[RetrievedChunk]


class Claim(BaseModel):
    text: NonEmpty
    chunk_id: NonEmpty
    quote: NonEmpty


class Draft(BaseModel):
    claims: list[Claim] = Field(max_length=12)


class Answer(Retrieval):
    status: Literal["answered", "insufficient_context"]
    answer: str
    claims: list[Claim]
