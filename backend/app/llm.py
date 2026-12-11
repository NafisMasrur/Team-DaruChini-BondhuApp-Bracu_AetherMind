"""Pluggable AI provider. The language model only writes friendly sentences, reads photos and makes embeddings.
It never decides an answer: math comes from SymPy and facts come from NCTB passages.

LLM_PROVIDER=none   -> works offline; template sentences, keyword search, no photo reading
LLM_PROVIDER=gemini -> Google Gemini REST API (set GEMINI_API_KEY)
"""
import base64
import logging

import httpx

from .config import settings

log = logging.getLogger("bondhu.llm")
_GEMINI = "https://generativelanguage.googleapis.com/v1beta/models"


class LLMUnavailable(Exception):
    pass


def enabled() -> bool:
    return settings.llm_provider == "gemini" and bool(settings.gemini_api_key)


def _post(url: str, body: dict, timeout: float = 30.0) -> dict:
    r = httpx.post(url, json=body, headers={"x-goog-api-key": settings.gemini_api_key}, timeout=timeout)
    r.raise_for_status()
    return r.json()


def _text_of(resp: dict) -> str:
    try:
        return "".join(p.get("text", "") for p in resp["candidates"][0]["content"]["parts"]).strip()
    except (KeyError, IndexError):
        raise LLMUnavailable("empty response")


def rewrite_friendly(facts: str, lang: str, student_question: str) -> str | None:
    """Turn checked facts into a short, warm reply. Returns None if no provider (caller uses templates)."""
    if not enabled():
        return None
    language = "Bangla (Bengali script)" if lang == "bn" else "simple English"
    prompt = (
        "You are Bondhu, a kind study friend for Bangladeshi class 9-12 students.\n"
        f"Rewrite the FACTS below as a short reply in {language}, at most 90 words.\n"
        "Rules: use only the FACTS, add no new facts, numbers or formulas; keep every number exactly; "
        "no greetings; end with one short encouraging line.\n\n"
        f"STUDENT ASKED: {student_question}\n\nFACTS:\n{facts}"
    )
    try:
        resp = _post(f"{_GEMINI}/{settings.gemini_model}:generateContent",
                     {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                      "generationConfig": {"temperature": 0.3, "maxOutputTokens": 400}})
        return _text_of(resp)
    except Exception as e:  # never break the answer because the sentence writer failed
        log.warning("rewrite failed: %s", e)
        return None


def read_photo(image: bytes, mime: str) -> str:
    """Read a photographed question into plain text."""
    if not enabled():
        raise LLMUnavailable("Photo reading needs an AI provider. Set LLM_PROVIDER=gemini and GEMINI_API_KEY.")
    prompt = ("Transcribe the exam or textbook question in this photo exactly, keeping Bangla in Bangla script "
              "and writing math in plain text (e.g. 30 m, 60°, x^2). Output only the question text.")
    resp = _post(f"{_GEMINI}/{settings.gemini_model}:generateContent", {
        "contents": [{"role": "user", "parts": [
            {"inline_data": {"mime_type": mime, "data": base64.b64encode(image).decode()}},
            {"text": prompt}]}],
        "generationConfig": {"temperature": 0.0, "maxOutputTokens": 500}}, timeout=60.0)
    return _text_of(resp)


def embed(text: str) -> list[float] | None:
    if not enabled():
        return None
    try:
        resp = _post(f"{_GEMINI}/{settings.gemini_embed_model}:embedContent",
                     {"content": {"parts": [{"text": text[:4000]}]}})
        return resp["embedding"]["values"]
    except Exception as e:
        log.warning("embed failed: %s", e)
        return None


def complete_json(prompt: str) -> dict | None:
    """Ask the model for a JSON object. Used only to classify a problem and copy its numbers."""
    if not enabled():
        return None
    import json
    try:
        resp = _post(f"{_GEMINI}/{settings.gemini_model}:generateContent",
                     {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                      "generationConfig": {"temperature": 0.0, "maxOutputTokens": 600,
                                           "responseMimeType": "application/json"}})
        return json.loads(_text_of(resp))
    except Exception as e:
        log.warning("json completion failed: %s", e)
        return None
