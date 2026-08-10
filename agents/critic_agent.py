"""
Critic Agent — Reflection / self-critique pattern.

Reviews the Diagnosis Agent's and Treatment Agent's output before it
reaches the farmer. Deliberately uses a DIFFERENT model family
(openai/gpt-4o-mini via OpenRouter) than the Diagnosis Agent
(anthropic/claude-3.5-haiku) so the critique is a genuinely independent
second opinion rather than the same model grading its own work.

If confidence is low or the retrieved evidence looks weak, the critic
downgrades the final answer and recommends consulting a local
agricultural extension officer instead of asserting a disease name with
false confidence.
"""
import json

from agents.message_protocol import AgentMessage
from models.model_router import call_model

SYSTEM_PROMPT = (
    "You are a quality-control reviewer for an AI plant disease diagnosis. "
    "You will see a proposed diagnosis, its confidence, and the treatment "
    "plan. Check: (1) does the reasoning actually match the cited sources, "
    "(2) is 'low' confidence being treated appropriately cautiously. "
    "Respond ONLY with compact JSON: "
    '{"approved": true/false, "final_note": "1-2 sentences shown to the farmer"}'
)


def _mock_review(confidence: str):
    approved = confidence != "low"
    note = (
        "Diagnosis confidence is low - please also consult your local agricultural "
        "extension office before applying treatment."
        if not approved else
        "Reviewed automatically; still confirm with a local expert before large-scale chemical use."
    )
    return json.dumps({"approved": approved, "final_note": note})


def review(diagnosis_payload: dict, treatment_payload: dict) -> AgentMessage:
    confidence = diagnosis_payload.get("confidence", "low")
    prompt = (
        f"Diagnosis: {diagnosis_payload.get('likely_disease')}\n"
        f"Confidence: {confidence}\n"
        f"Reasoning: {diagnosis_payload.get('reasoning')}\n"
        f"Sources used: {diagnosis_payload.get('sources_used')}\n"
        f"Treatment plan: {json.dumps(treatment_payload)}"
    )

    raw = call_model(
        role="critic",
        prompt=prompt,
        system=SYSTEM_PROMPT,
        json_mode=True,
        mock_fn=lambda: _mock_review(confidence),
    )
    try:
        result = json.loads(raw)
    except Exception:
        result = json.loads(_mock_review(confidence))

    return AgentMessage(
        sender="CriticAgent",
        receiver="Orchestrator",
        intent="review_result",
        payload=result,
    )
