from pathlib import Path
from threading import Lock

import faiss
import numpy as np

from backend.core.config import ROOT, Settings
from backend.core.errors import LabError
from backend.schemas import Chunk, RetrievedChunk
from backend.services.documents import load_chunks


class Retriever:
    def __init__(self, settings: Settings, directory: Path = ROOT / "data/documents", encoder=None):
        self.settings = settings
        self.directory = directory
        self.encoder = encoder
        self._lock = Lock()
        self.chunks: list[Chunk] = []
        self.index = None

    def _vectors(self, texts: list[str]) -> np.ndarray:
        try:
            if self.encoder is None:
                from sentence_transformers import SentenceTransformer

                self.encoder = SentenceTransformer(
                    self.settings.embedding_model, device="cpu", cache_folder=str(ROOT / ".model-cache")
                )
            values = self.encoder.encode(texts, convert_to_numpy=True, show_progress_bar=False)
            vectors = np.array(values, dtype=np.float32, order="C", copy=True)
            if (vectors.ndim != 2 or vectors.shape[0] != len(texts) or not np.isfinite(vectors).all()
                    or (np.linalg.norm(vectors, axis=1) == 0).any()):
                raise ValueError("Invalid embeddings")
            faiss.normalize_L2(vectors)
            return vectors
        except Exception as exc:
            raise LabError(
                "Embedding generation failed. Check EMBEDDING_MODEL, dependencies, and access to "
                "the model on first use, or set EMBEDDING_MODEL to a local model directory."
            ) from exc

    def search(self, question: str, top_k: int) -> list[RetrievedChunk]:
        with self._lock:
            if self.index is None:
                chunks = load_chunks(self.directory, self.settings.chunk_words, self.settings.chunk_overlap)
                vectors = self._vectors([f"{c.title}\n{c.section}\n{c.text}" for c in chunks])
                index = faiss.IndexFlatIP(vectors.shape[1])
                index.add(vectors)
                self.chunks, self.index = chunks, index
            query = self._vectors([question])
            scores, positions = self.index.search(query, min(top_k, len(self.chunks)))
            return [
                RetrievedChunk(**self.chunks[int(pos)].model_dump(), score=float(score))
                for pos, score in zip(positions[0], scores[0], strict=True)
            ]
