import json
from typing import TypeVar

import httpx
from pydantic import BaseModel

from backend.core.config import Settings
from backend.core.errors import LabError

Model = TypeVar("Model", bound=BaseModel)


class Gemini:
    def __init__(self, settings: Settings):
        self.settings = settings

    def require_key(self) -> str:
        key = self.settings.gemini_api_key.get_secret_value().strip()
        if not key:
            raise LabError("Set GEMINI_API_KEY in the repository .env file and restart the API or CLI.")
        return key

    def generate(self, instruction: str, data: dict, schema: type[Model]) -> Model:
        key = self.require_key()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.settings.gemini_model}:generateContent"
        payload = {
            "systemInstruction": {"parts": [{"text": instruction}]},
            "contents": [{"role": "user", "parts": [{"text": json.dumps(data, ensure_ascii=False)}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "responseJsonSchema": schema.model_json_schema()},
        }
        try:
            response = httpx.post(url, headers={"x-goog-api-key": key}, json=payload, timeout=45)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status == 429:
                raise LabError("Gemini quota or rate limit reached. Try again later.", 429) from exc
            if status in {400, 401, 403, 404}:
                raise LabError("Gemini rejected the request. Check the API key, model, and project access.", 502) from exc
            raise LabError("Gemini returned an upstream service error.", 502) from exc
        except httpx.TimeoutException as exc:
            raise LabError("Gemini timed out. Try again later.", 504) from exc
        except httpx.RequestError as exc:
            raise LabError("Could not connect to Gemini. Check the server network connection.", 502) from exc
        try:
            candidate = response.json()["candidates"][0]
            if candidate["finishReason"] != "STOP":
                raise ValueError("Incomplete response")
            parts = candidate["content"]["parts"]
            if not isinstance(parts, list) or any(not isinstance(part, dict) for part in parts):
                raise ValueError("Invalid content parts")
            content = "".join(part["text"] for part in parts
                              if "text" in part and not part.get("thought"))
            return schema.model_validate_json(content)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise LabError("Gemini returned an incomplete or invalid structured response.", 502) from exc
