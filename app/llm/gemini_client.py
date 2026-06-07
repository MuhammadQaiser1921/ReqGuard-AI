from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

import httpx

from app.core.config import settings
from app.core.errors import LLMServiceUnavailableError

logger = logging.getLogger(__name__)


class GeminiClient:
    def __init__(self) -> None:
        self.api_key = (settings.gemini_api_key or "").strip()
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.model = settings.gemini_model.strip()
        self.timeout = settings.gemini_timeout_seconds
        self.max_retries = max(0, settings.gemini_max_retries)
        self.retry_backoff_seconds = max(0.1, settings.gemini_retry_backoff_seconds)

    async def generate_json(self, prompt: str) -> dict[str, Any]:
        raw = await self.generate_text(prompt, response_mime_type="application/json")
        return self._extract_json(raw)

    async def generate_text(self, prompt: str, response_mime_type: str | None = None) -> str:
        data = await self._generate(prompt, response_mime_type=response_mime_type)
        text = self._extract_text(data)
        if not text:
            raise ValueError("Gemini returned an empty response.")
        return text

    async def _generate(self, prompt: str, response_mime_type: str | None = None) -> dict[str, Any]:
        if not self.api_key:
            raise LLMServiceUnavailableError("Gemini API key is not configured")

        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}],
                }
            ],
            "generationConfig": {"temperature": 0.1},
        }
        if response_mime_type:
            payload["generationConfig"]["responseMimeType"] = response_mime_type

        url = f"{self.base_url}/models/{self.model}:generateContent"
        headers = {"x-goog-api-key": self.api_key}

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.max_retries + 1):
                try:
                    response = await client.post(url, headers=headers, json=payload)
                    if response.status_code in {429, 500, 502, 503, 504} and attempt < self.max_retries:
                        retry_after = self._retry_after_seconds(response)
                        delay = retry_after or (self.retry_backoff_seconds * (2**attempt))
                        await asyncio.sleep(delay)
                        continue
                    if response.status_code >= 400:
                        details = self._extract_error_details(response)
                        raise LLMServiceUnavailableError(
                            f"Gemini generation request failed ({response.status_code}): {details}"
                        )
                    try:
                        return response.json()
                    except ValueError as exc:
                        raise LLMServiceUnavailableError("Gemini returned invalid JSON payload") from exc
                except httpx.HTTPError as exc:
                    if attempt < self.max_retries and self._is_retryable_http_error(exc):
                        await asyncio.sleep(self.retry_backoff_seconds * (2**attempt))
                        continue
                    raise LLMServiceUnavailableError(f"Gemini generation request failed: {exc}") from exc
                except LLMServiceUnavailableError:
                    raise

        raise LLMServiceUnavailableError("Gemini generation request failed after retries")

    async def is_available(self) -> bool:
        if not self.api_key or not self.model:
            return False

        url = f"{self.base_url}/models/{self.model}"
        headers = {"x-goog-api-key": self.api_key}
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                data = response.json()
            return isinstance(data, dict) and bool(data.get("name"))
        except (httpx.HTTPError, ValueError):
            return False

    def _is_retryable_http_error(self, exc: Exception) -> bool:
        if isinstance(exc, httpx.TimeoutException):
            return True
        if isinstance(exc, httpx.HTTPStatusError):
            return exc.response.status_code in {429, 500, 502, 503, 504}
        if isinstance(exc, httpx.TransportError):
            return True
        return False

    def _retry_after_seconds(self, response: httpx.Response) -> float | None:
        raw = response.headers.get("Retry-After")
        if not raw:
            return None
        try:
            value = float(raw)
        except ValueError:
            return None
        return max(0.0, value)

    def _extract_error_details(self, response: httpx.Response) -> str:
        try:
            data = response.json()
        except ValueError:
            text = (response.text or "").strip()
            return text[:280] if text else "No error details provided"

        if isinstance(data, dict):
            error = data.get("error")
            if isinstance(error, dict):
                message = str(error.get("message", "")).strip()
                status = str(error.get("status", "")).strip()
                if message and status:
                    return f"{status}: {message}"
                if message:
                    return message
        return str(data)[:280]

    def _extract_text(self, data: dict[str, Any]) -> str:
        candidates = data.get("candidates") if isinstance(data, dict) else None
        if not isinstance(candidates, list):
            return ""

        for candidate in candidates:
            if not isinstance(candidate, dict):
                continue
            content = candidate.get("content")
            if not isinstance(content, dict):
                continue
            parts = content.get("parts")
            if not isinstance(parts, list):
                continue
            for part in parts:
                if not isinstance(part, dict):
                    continue
                text = part.get("text")
                if text:
                    return str(text).strip()
        return ""

    def _extract_json(self, raw: str) -> dict[str, Any]:
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.strip("`")
            raw = raw.replace("json", "", 1).strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            start = raw.find("{")
            end = raw.rfind("}")
            if start == -1 or end == -1 or end <= start:
                logger.error("Failed to parse LLM JSON output: %s", raw)
                raise
            return json.loads(raw[start : end + 1])
