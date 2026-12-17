import json

import pytest
from pydantic import ValidationError

from backend.core.config import ROOT, Settings
from backend.core.errors import LabError
from backend.services.documents import load_chunks
from backend.services.retrieval import Retriever
from evaluation.run import read_cases


def test_chunk_windows_and_references(tmp_path):
    (tmp_path / "example.md").write_text(
        "# Draft\n## Limits\none  two three four five six seven eight nine ten\n"
        "## References\n[More](https://example.org)", encoding="utf-8-sig",
    )
    chunks = load_chunks(tmp_path, 6, 2)
    assert [c.text for c in chunks] == ["one two three four five six", "five six seven eight nine ten"]
    assert [c.chunk_id for c in chunks] == ["example#1", "example#2"]
    assert all(c.section == "Limits" and c.title == "Draft" for c in chunks)


def test_fenced_code_keeps_literal_markdown_characters(tmp_path):
    literal = "const label = `[item](https://example.org)`"
    (tmp_path / "example.md").write_text(f"# Node\n```js\n{literal}\n```", encoding="utf-8")
    assert load_chunks(tmp_path, 20, 0)[0].text == literal


def test_empty_corpus_retries_after_repair(retriever):
    for path in retriever.directory.glob("*.md"):
        path.unlink()
    with pytest.raises(LabError, match="No searchable"):
        retriever.search("Redis", 1)
    (retriever.directory / "new.md").write_text("# Redis\nTTL expiry.", encoding="utf-8")
    assert retriever.search("Redis", 1)[0].document_id == "new"


def test_embedding_error_preserves_unbuilt_index(settings, retriever):
    class BrokenEncoder:
        def encode(self, texts, **kwargs):
            raise RuntimeError("failed to load")
    broken = Retriever(settings, retriever.directory, BrokenEncoder())
    with pytest.raises(LabError, match="EMBEDDING_MODEL"):
        broken.search("test", 1)
    assert broken.index is None


def test_stride_validation():
    with pytest.raises(ValidationError, match="CHUNK_OVERLAP"):
        Settings(_env_file=None, chunk_words=16, chunk_overlap=16)


def test_corpus_manifest_and_evaluation_agree():
    metadata = json.loads((ROOT / "data/metadata.json").read_text(encoding="utf-8"))
    docs = ROOT / "data/documents"
    assert len(metadata) >= 25 and len({d["topic"] for d in metadata}) == 8
    assert sorted(d["file"] for d in metadata) == sorted(p.name for p in docs.glob("*.md"))
    for d in metadata:
        content = (docs / d["file"]).read_text(encoding="utf-8")
        assert d["file"] == d["id"] + ".md"
        assert content.startswith("# " + d["title"] + "\n") and d["references"][0] in content
    cases = read_cases(ROOT / "evaluation/questions.json")
    assert sum(bool(q.expected_document_ids) for q in cases) >= 30
    assert any(not q.expected_document_ids for q in cases)
    assert {d["id"] for d in metadata} == {key for q in cases for key in q.expected_document_ids}
