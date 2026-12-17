from fastapi import APIRouter, Request

from backend.schemas import Answer, QuestionRequest, Retrieval
from backend.services.answering import generate_answer

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/retrieve")
def retrieve(body: QuestionRequest, request: Request) -> Retrieval:
    state = request.app.state
    chunks = state.retriever.search(body.question, body.top_k or state.settings.top_k)
    return Retrieval(chunks=chunks)


@router.post("/ask")
def ask(body: QuestionRequest, request: Request) -> Answer:
    state = request.app.state
    state.gemini.require_key()
    chunks = state.retriever.search(body.question, body.top_k or state.settings.top_k)
    return generate_answer(body.question, chunks, state.gemini, state.settings.min_similarity)
