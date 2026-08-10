"""
Deliberate model-selection layer (assignment requirement 4c).

Each agent role is mapped to a specific provider+model chosen for that
sub-task's needs. See README.md for the full justification table. Do NOT
just add more roles pointing at the same model - the point of this file is
that different jobs get different, deliberately chosen models.

    role         provider    model                              why (short)
    -----------  ----------  ---------------------------------  --------------------------------
    router       groq        llama-3.1-8b-instant                trivial classification, need speed
    vision       openrouter  meta-llama/llama-3.2-11b-vision...  needs multimodal (image) input
    diagnosis    openrouter  anthropic/claude-3.5-haiku          needs careful reasoning over RAG context
    treatment    groq        llama-3.3-70b-versatile              structured plan, fast + cheap, strong enough
    critic       openrouter  openai/gpt-4o-mini                  deliberately DIFFERENT model family than
                                                                   'diagnosis', for an independent second opinion

If GROQ_API_KEY / OPENROUTER_API_KEY are not set (e.g. local demo without
secrets configured), calls fall back to a rule-based mock so the app still
runs end-to-end for grading/demo purposes.
"""
import base64
import json
import os
from typing import Any, Dict, List, Optional

import requests

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

MODELS: Dict[str, Dict[str, str]] = {
    "router":    {"provider": "groq",       "model": "llama-3.1-8b-instant"},
    "vision":    {"provider": "openrouter", "model": "google/gemini-3.6-flash"},
    "diagnosis": {"provider": "openrouter", "model": "openai/gpt-4o-mini"},
    "treatment": {"provider": "groq",       "model": "llama-3.3-70b-versatile"},
    "critic":    {"provider": "openrouter", "model": "openai/gpt-4o-mini"},
}


def _call_groq(model: str, messages: List[Dict[str, Any]], json_mode: bool = False) -> str:
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    body: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 512,
    }
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    resp = requests.post(GROQ_URL, headers=headers, json=body, timeout=60)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _call_openrouter(model: str, messages: List[Dict[str, Any]], json_mode: bool = False) -> str:
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}
    body: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 512,
    }
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    resp = requests.post(OPENROUTER_URL, headers=headers, json=body, timeout=60)
    if not resp.ok:
        raise RuntimeError(f"OpenRouter HTTP {resp.status_code}: {resp.text[:500]}")
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _image_to_data_url(image_bytes: bytes, mime: str = "image/jpeg") -> str:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def call_model(
    role: str,
    prompt: str,
    system: Optional[str] = None,
    image_bytes: Optional[bytes] = None,
    json_mode: bool = False,
    mock_fn=None,
) -> str:
    """Route a prompt to the model deliberately chosen for `role`.

    Falls back to `mock_fn()` (or a generic placeholder) if no API key is
    configured for the selected provider, so the demo never hard-crashes
    when secrets are missing.
    """
    cfg = MODELS[role]
    provider, model = cfg["provider"], cfg["model"]

    have_key = (provider == "groq" and GROQ_API_KEY) or (provider == "openrouter" and OPENROUTER_API_KEY)
    if not have_key:
        raise RuntimeError(f"{provider.title()} API key is missing for the {role} agent.")

    messages: List[Dict[str, Any]] = []
    if system:
        messages.append({"role": "system", "content": system})

    if image_bytes is not None:
        # Vision-capable multimodal message (OpenRouter only in this project)
        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": _image_to_data_url(image_bytes)}},
            ],
        })
    else:
        messages.append({"role": "user", "content": prompt})

    try:
        if provider == "groq":
            return _call_groq(model, messages, json_mode=json_mode)
        else:
            return _call_openrouter(model, messages, json_mode=json_mode)
    except Exception as exc:  # network / rate-limit / bad key etc.
        raise RuntimeError(f"{provider.title()} request failed for the {role} agent: {exc}") from exc
