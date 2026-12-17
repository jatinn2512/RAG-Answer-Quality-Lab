import httpx
import pytest
from fastapi.testclient import TestClient

from backend.core.config import Settings
from backend.main import create_app


def claim(chunk="cache#1", quote="A Redis key expires after its TTL."):
    return {"text": "Redis can expire a key using its TTL.", "chunk_id": chunk, "quote": quote}


def test_answer_contains_verified_source_and_context(client, mock_provider):
    calls = mock_provider({"claims": [claim()]})
    response = client.post("/api/ask", json={"question": "  Redis TTL?  ", "top_k": 2})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "answered" and "[cache#1]" in data["answer"]
    assert data["claims"] == [claim()]
    assert len(data["chunks"]) == 2
    url, payload, headers = calls[0]
    assert headers["x-goog-api-key"] == "fixture" and "fixture" not in url
    assert "volume#1" not in payload["contents"][0]["parts"][0]["text"]


@pytest.mark.parametrize("draft", [
    {"claims": []}, {"claims": [claim("absent#1")]}, {"claims": [claim(quote="Made-up passage")]},
    {"claims": [claim(), claim("volume#1", "A volume preserves data.")]},
])
def test_abstains_for_insufficient_or_unverified_evidence(client, mock_provider, draft):
    mock_provider(draft)
    result = client.post("/api/ask", json={"question": "Redis?"}).json()
    assert result["status"] == "insufficient_context"
    assert result["claims"] == []
    assert "enough information" in result["answer"]


def test_unrelated_question_skips_generation(client, mock_provider):
    requests = mock_provider()
    result = client.post("/api/ask", json={"question": "How do I bake a loaf?"}).json()
    assert result["status"] == "insufficient_context"
    assert result["chunks"] and not requests


def test_missing_key_before_index_or_network(mock_provider):
    c = TestClient(create_app(Settings(_env_file=None, gemini_api_key="")))
    calls = mock_provider()
    assert c.get("/api/health").json() == {"status": "ok"}
    response = c.post("/api/ask", json={"question": "Redis?"})
    assert response.status_code == 503 and "GEMINI_API_KEY" in response.json()["detail"]
    assert not calls


def test_retrieval_orders_and_caps_k_without_key(client):
    client.app.state.settings.gemini_api_key = Settings(_env_file=None, gemini_api_key="").gemini_api_key
    data = client.post("/api/retrieve", json={"question": "volume", "top_k": 20}).json()["chunks"]
    assert [c["document_id"] for c in data] == ["volume", "cache"]
    assert data[0]["score"] == pytest.approx(1.0)
    assert len(client.post("/api/retrieve", json={"question": "Redis", "top_k": 1}).json()["chunks"]) == 1


@pytest.mark.parametrize("body", [
    {"question": " "}, {"question": "x" * 2001}, {"question": "a", "top_k": 0},
    {"question": "a", "top_k": 21}, {"question": "a", "extra": True},
])
def test_invalid_requests(client, body):
    assert client.post("/api/ask", json=body).status_code == 422


@pytest.mark.parametrize(("upstream", "status"), [
    (429, 429), (403, 502), ({}, 502), (httpx.ReadTimeout("timeout"), 504),
    (httpx.ConnectError("connection failed"), 502),
])
def test_provider_failures_are_distinct_from_abstentions(client, mock_provider, upstream, status):
    mock_provider(upstream)
    response = client.post("/api/ask", json={"question": "Redis?"})
    assert response.status_code == status
    assert "fixture" not in response.text and "detail" in response.json()


@pytest.mark.parametrize("candidate", [None, {"finishReason": "STOP", "content": {"parts": ["text"]}}])
def test_malformed_provider_envelope_returns_upstream_error(client, monkeypatch, candidate):
    def malformed_response(url, **kwargs):
        return httpx.Response(200, request=httpx.Request("POST", url), json={"candidates": [candidate]})

    monkeypatch.setattr(httpx, "post", malformed_response)
    response = client.post("/api/ask", json={"question": "Redis?"})
    assert response.status_code == 502
    assert "invalid structured response" in response.json()["detail"]
