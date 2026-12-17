import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, TypeAdapter

from backend.core.config import ROOT, Settings
from backend.core.errors import LabError
from backend.schemas import NonEmpty, QuestionText
from backend.services.answering import generate_answer
from backend.services.gemini import Gemini
from backend.services.retrieval import Retriever
from evaluation.metrics import judge_claims, retrieval_hit


class Case(BaseModel):
    id: NonEmpty
    question: QuestionText
    expected_document_ids: list[NonEmpty]
    expected_answer: NonEmpty


def read_cases(path: Path) -> list[Case]:
    cases = TypeAdapter(list[Case]).validate_json(path.read_bytes())
    if not cases or len({q.id for q in cases}) != len(cases):
        raise ValueError("Evaluation needs at least one question and unique question IDs.")
    documents = {p.stem for p in (ROOT / "data/documents").glob("*.md")}
    for case in cases:
        missing = set(case.expected_document_ids) - documents
        if missing:
            raise ValueError(f"{case.id} references unknown documents: {sorted(missing)}")
    return cases


def evaluate(cases: list[Case], retriever: Retriever, gemini: Gemini, settings: Settings,
             top_k: int, with_judge: bool) -> dict:
    rows = []
    context = {}
    for case in cases:
        chunks = retriever.search(case.question, top_k)
        for chunk in chunks:
            context[chunk.chunk_id] = chunk.model_dump(exclude={"score"})
        row = {
            **case.model_dump(),
            "retrieved": [c.model_dump(include={"document_id", "chunk_id", "score"}) for c in chunks],
            "hit": retrieval_hit(case.expected_document_ids, chunks),
            "answer_status": "not_requested", "answer": None, "claims": [],
            "judge_status": "not_requested", "verdicts": [], "faithfulness": None,
            "error": None,
        }
        rows.append(row)
        if not with_judge:
            continue
        if not settings.gemini_api_key.get_secret_value().strip():
            row.update(answer_status="missing_key", judge_status="missing_key",
                       error="Set GEMINI_API_KEY to run generation and judging.")
            continue
        try:
            answer = generate_answer(case.question, chunks, gemini, settings.min_similarity)
            row.update(answer=answer.answer, answer_status=answer.status,
                       claims=[claim.model_dump() for claim in answer.claims])
        except LabError as exc:
            row.update(answer_status="error", judge_status="generation_error", error=str(exc))
            continue
        if not answer.claims:
            row["judge_status"] = "abstained"
            continue
        try:
            verdicts = judge_claims(answer, gemini, settings.min_similarity)
        except LabError as exc:
            row.update(judge_status="judge_error", error=str(exc))
            continue
        row.update(judge_status="scored", verdicts=[v.model_dump() for v in verdicts],
                   faithfulness=sum(v.label == "supported" for v in verdicts) / len(verdicts))

    eligible = [r["hit"] for r in rows if r["hit"] is not None]
    verdicts = [v for r in rows for v in r["verdicts"]]
    supported = sum(v["label"] == "supported" for v in verdicts)
    return {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "settings": {**settings.model_dump(exclude={"gemini_api_key"}), "top_k": top_k, "with_judge": with_judge},
        "summary": {
            "questions": len(rows), "hits": sum(eligible), "eligible_questions": len(eligible),
            "retrieval_hit_rate": sum(eligible) / len(eligible) if eligible else None,
            "supported_claims": supported, "judged_claims": len(verdicts),
            "faithfulness": supported / len(verdicts) if verdicts else None,
            "judge_status_counts": dict(Counter(r["judge_status"] for r in rows)),
        },
        "questions": rows, "context": context,
    }


def percentage(value: float | None) -> str:
    return "unscored" if value is None else f"{value:.1%}"


def summary_text(report: dict) -> str:
    s = report["summary"]
    misses = [r["id"] for r in report["questions"] if r["hit"] is False]
    faithfulness = (
        f"{percentage(s['faithfulness'])} ({s['supported_claims']}/{s['judged_claims']} claims supported)"
        if s["judged_claims"] else "unscored (zero judged claims)"
    )
    lines = [
        "# Evaluation summary", "",
        f"Embedding model: {report['settings']['embedding_model']}",
        f"\nQuestions: {s['questions']}. Questions with a relevant document: {s['eligible_questions']}.",
        f"\nRetrieval hit rate @{report['settings']['top_k']}: {percentage(s['retrieval_hit_rate'])} "
        f"({s['hits']}/{s['eligible_questions']} eligible questions).",
        f"\nAnswer faithfulness: {faithfulness}.",
        "\nQuestion counts by judge status: " + ", ".join(
            f"{status} = {count}" for status, count in s["judge_status_counts"].items()
        ) + ".",
        "\nRetrieval misses: " + (", ".join(misses) if misses else "none") + ".",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate the local RAG pipeline.")
    parser.add_argument("--dataset", type=Path, default=ROOT / "evaluation/questions.json")
    parser.add_argument("--output", type=Path, default=ROOT / "evaluation/results")
    parser.add_argument("--top-k", type=int, choices=range(1, 21), metavar="1..20")
    parser.add_argument("--with-judge", action="store_true", help="Send questions and context to Gemini.")
    args = parser.parse_args()
    try:
        settings = Settings()
        cases = read_cases(args.dataset)
        report = evaluate(cases, Retriever(settings), Gemini(settings), settings,
                          args.top_k or settings.top_k, args.with_judge)
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / "results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                                  encoding="utf-8")
        summary = summary_text(report)
        (args.output / "summary.md").write_text(summary, encoding="utf-8")
        print(summary)
        if any(row["error"] for row in report["questions"]):
            print("Some generation or judge requests were unavailable. See results.json.", file=sys.stderr)
            return 1
    except (OSError, LabError, ValueError) as exc:
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
