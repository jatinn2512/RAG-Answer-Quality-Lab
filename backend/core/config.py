from pathlib import Path
from typing import Annotated, Self

from pydantic import Field, SecretStr, StringConstraints, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]
TopK = Annotated[int, Field(ge=1, le=20)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env", env_file_encoding="utf-8", extra="ignore", hide_input_in_errors=True
    )

    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9._-]+$")] = "gemini-3.5-flash-lite"
    embedding_model: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] = (
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    chunk_words: int = Field(default=100, ge=8, le=1000)
    chunk_overlap: int = Field(default=16, ge=0)
    top_k: TopK = 4
    min_similarity: float = Field(default=0.30, ge=-1, le=1)

    @model_validator(mode="after")
    def positive_stride(self) -> Self:
        if self.chunk_overlap >= self.chunk_words:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_WORDS.")
        return self
