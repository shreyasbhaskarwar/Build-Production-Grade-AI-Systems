"""LLM access lives behind a service layer — never call vendors from route handlers."""

from __future__ import annotations

import asyncio
import logging

import httpx

from app.config import settings

logger = logging.getLogger("acme.llm")


class LLMService:
    async def complete(self, prompt: str, *, request_id: str) -> str:
        last_error: Exception | None = None
        for attempt in range(1, settings.llm_max_retries + 2):
            try:
                return await asyncio.wait_for(
                    self._complete_once(prompt, request_id=request_id, attempt=attempt),
                    timeout=settings.llm_timeout_seconds,
                )
            except Exception as exc:  # noqa: BLE001 - demo: show retry wrapper
                last_error = exc
                logger.warning(
                    "llm_attempt_failed",
                    extra={"request_id": request_id, "attempt": attempt, "error": str(exc)},
                )
                await asyncio.sleep(0.2 * attempt)
        raise RuntimeError(f"LLM failed after retries: {last_error}")

    async def _complete_once(self, prompt: str, *, request_id: str, attempt: int) -> str:
        if settings.llm_provider == "openai" and settings.openai_api_key:
            return await self._openai(prompt, request_id=request_id)

        # Deterministic mock for classroom demos
        logger.info("llm_mock_complete", extra={"request_id": request_id, "attempt": attempt})
        return (
            f"[mock:{settings.llm_model}] Acme assistant received your question: {prompt!r}. "
            "Week 1 has no enterprise retrieval yet — answers are generic."
        )

    async def _openai(self, prompt: str, *, request_id: str) -> str:
        headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
        payload = {
            "model": settings.llm_model,
            "messages": [
                {"role": "system", "content": "You are the Acme Manufacturing enterprise assistant."},
                {"role": "user", "content": prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            resp = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            logger.info("llm_openai_complete", extra={"request_id": request_id})
            return data["choices"][0]["message"]["content"]
