from json import dumps

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient

from backend.core.config import Settings
from backend.main import create_app
from backend.services.retrieval import Retriever


class TinyEncoder:
    """Deterministic topics for tests of actual FAISS ranking; no model download."""
    def encode(self, texts, **kwargs):
        return np.array([[int("redis" in s.lower()), int("volume" in s.lower()), 0.1]
                         for s in texts], dtype=np.float32)


@pytest.fixture
def settings():
    return Settings(_env_file=None, gemini_api_key="fixture", min_similarity=0.3)


@pytest.fixture
def retriever(settings, tmp_path):
    (tmp_path / "cache.md").write_text(
        "# Redis\n## Expiry\nA Redis key expires after its TTL.\n## References\n[Manual](https://example.org)",
        encoding="utf-8",
    )
    (tmp_path / "volume.md").write_text("# Volume\n## Storage\nA volume preserves data.", encoding="utf-8")
    return Retriever(settings, tmp_path, TinyEncoder())


@pytest.fixture
def client(settings, retriever):
    app = create_app(settings)
    app.state.retriever = retriever
    return TestClient(app)


@pytest.fixture
def mock_provider(monkeypatch):
    def install(*outputs):
        replies = iter(outputs)
        requests = []

        def post(url, *, json: dict, headers, timeout):
            requests.append((url, json, headers))
            output = next(replies)
            request = httpx.Request("POST", url)
            if isinstance(output, int):
                return httpx.Response(output, json={}, request=request)
            if isinstance(output, Exception):
                raise output
            return httpx.Response(200, request=request, json={"candidates": [{
                "finishReason": "STOP", "content": {"parts": [{"text": dumps(output)}]},
            }]})

        monkeypatch.setattr(httpx, "post", post)
        return requests
    return install
