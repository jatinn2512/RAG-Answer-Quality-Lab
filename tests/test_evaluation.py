import json
import sys

import pytest

from backend.services.gemini import Gemini
from evaluation.metrics import retrieval_hit
from evaluation.run import Case, evaluate, main, read_cases, summary_text


def case(expected):
    return Case(id="example", question="Redis TTL?", expected_document_ids=expected, expected_answer="Expires.")


def test_hit_is_document_based_and_excludes_unanswerable(retriever):
    chunks = retriever.search("Redis", 1)
    assert retrieval_hit(["absent", "cache"], chunks) is True
    assert retrieval_hit(["volume"], chunks) is False
    assert retrieval_hit([], chunks) is None


def test_retrieval_only_uses_all_eligible_questions(settings, retriever, mock_provider):
    calls = mock_provider()
    report = evaluate([case(["cache"]), case(["volume"]), case([])], retriever,
                      Gemini(settings), settings, 1, False)
    assert report["summary"]["retrieval_hit_rate"] == 0.5
    assert report["summary"]["faithfulness"] is None
    assert report["summary"]["judge_status_counts"] == {"not_requested": 3}
    assert "unscored" in summary_text(report)
    assert not calls and "gemini_api_key" not in report["settings"]


def test_missing_key_retains_hits(settings, retriever):
    settings = settings.model_copy(update={"gemini_api_key": type(settings.gemini_api_key)("")})
    report = evaluate([case(["cache"])], retriever, Gemini(settings), settings, 1, True)
    assert report["summary"]["retrieval_hit_rate"] == 1
    assert report["questions"][0]["judge_status"] == "missing_key"
    assert report["summary"]["faithfulness"] is None


QUOTE = "A Redis key expires after its TTL."
DRAFT = {"claims": [
    {"text": "A key can expire.", "quote": QUOTE, "chunk_id": "cache#1"},
    {"text": "Keys never expire.", "quote": QUOTE, "chunk_id": "cache#1"},
]}
GOOD = {"claim_number": 1, "label": "supported", "reason": "The passage mentions expiry."}
BAD = {"claim_number": 2, "label": "unsupported", "reason": "Contradicts the passage."}


def test_judge_scores_claims_and_exposes_coverage(settings, retriever, mock_provider):
    calls = mock_provider(DRAFT, {"verdicts": [BAD, GOOD]}, {"claims": []})
    report = evaluate([case(["cache"]), case([])], retriever, Gemini(settings), settings, 2, True)
    s = report["summary"]
    assert s["faithfulness"] == 0.5 and s["judged_claims"] == 2
    assert s["judge_status_counts"] == {"scored": 1, "abstained": 1}
    generation_input = json.loads(calls[0][1]["contents"][0]["parts"][0]["text"])
    judge_input = json.loads(calls[1][1]["contents"][0]["parts"][0]["text"])
    assert set(judge_input) == {"claims", "passages"}
    assert len(report["questions"][0]["retrieved"]) == 2
    assert judge_input["passages"] == generation_input["passages"] == [
        {"chunk_id": "cache#1", "title": "Redis", "section": "Expiry", "text": QUOTE}
    ]


def test_overall_faithfulness_weights_individual_claims(settings, retriever, mock_provider):
    single_claim = {"claims": [DRAFT["claims"][0]]}
    mock_provider(DRAFT, {"verdicts": [GOOD, BAD]}, single_claim, {"verdicts": [GOOD]})
    report = evaluate([case(["cache"]), case(["cache"])], retriever, Gemini(settings), settings, 1, True)
    assert [row["faithfulness"] for row in report["questions"]] == [0.5, 1.0]
    assert report["summary"]["supported_claims"] == 2
    assert report["summary"]["judged_claims"] == 3
    assert report["summary"]["faithfulness"] == pytest.approx(2 / 3)


@pytest.mark.parametrize(("outputs", "status"), [
    ([429], "generation_error"), ([DRAFT, 429], "judge_error"),
    ([DRAFT, {"verdicts": [GOOD, GOOD]}], "judge_error"),
    ([DRAFT, {"verdicts": [GOOD]}], "judge_error"),
])
def test_unavailable_verdict_is_never_scored(settings, retriever, mock_provider, outputs, status):
    mock_provider(*outputs)
    report = evaluate([case(["cache"])], retriever, Gemini(settings), settings, 1, True)
    assert report["summary"]["judged_claims"] == 0
    assert report["questions"][0]["judge_status"] == status
    assert report["questions"][0]["faithfulness"] is None


def test_cli_writes_auditable_report(tmp_path, monkeypatch, retriever, mock_provider):
    calls = mock_provider()
    dataset = tmp_path / "questions.json"
    dataset.write_text(json.dumps([case(["redis-expiration"]).model_dump()]), encoding="utf-8")
    monkeypatch.setattr("evaluation.run.Retriever", lambda settings: retriever)
    monkeypatch.setattr(sys, "argv", ["evaluation.run", "--dataset", str(dataset),
                                     "--output", str(tmp_path), "--top-k", "1"])
    assert main() == 0 and not calls
    report = json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))
    assert report["questions"][0]["hit"] is False
    assert report["context"]["cache#1"]["text"] == QUOTE
    assert "example" in (tmp_path / "summary.md").read_text(encoding="utf-8")


def test_invalid_dataset_references(tmp_path):
    dataset = tmp_path / "invalid.json"
    dataset.write_text(json.dumps([case(["missing"]).model_dump()]), encoding="utf-8")
    with pytest.raises(ValueError, match="unknown documents"):
        read_cases(dataset)
