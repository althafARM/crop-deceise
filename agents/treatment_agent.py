"""
Treatment Agent — Planning / task-decomposition pattern.

Breaks "what should the farmer do" into a structured plan with distinct
phases rather than one blob of advice: immediate action, chemical
treatment, organic/cultural treatment, and prevention for next season.
Uses the fast/cheap Groq 70B model - structured plan generation from an
already-identified disease doesn't need the most expensive reasoning
model, just needs to be well-organized.
"""
import json

from agents.message_protocol import AgentMessage
from models.model_router import call_model

SYSTEM_PROMPT = (
    "You are an agricultural extension advisor. Given a diagnosed chilli "
    "plant disease and supporting reference text, produce a treatment plan "
    "decomposed into exactly these steps. Respond ONLY with compact JSON: "
    '{"immediate_action": "...", "chemical_treatment": "...", '
    '"organic_treatment": "...", "prevention": "..."} '
    "Keep each field to 1-2 practical sentences."
)


def _mock_plan():
    return json.dumps({
        "immediate_action": "[DEMO MODE] Isolate/inspect affected plants and remove visibly infected material.",
        "chemical_treatment": "[DEMO MODE] See the matched reference document for chemical options.",
        "organic_treatment": "[DEMO MODE] See the matched reference document for organic options.",
        "prevention": "[DEMO MODE] Practice crop rotation and field sanitation.",
    })


def plan(diagnosis_payload: dict) -> AgentMessage:
    disease = diagnosis_payload.get("likely_disease", "Unknown")
    context = "\n\n".join(
        f"[{c['source']}] {c['text']}" for c in diagnosis_payload.get("retrieved_chunks", [])
    )
    prompt = f"Diagnosed disease: {disease}\n\nReference material:\n{context}\n\nProduce the treatment plan."

    raw = call_model(
        role="treatment",
        prompt=prompt,
        system=SYSTEM_PROMPT,
        json_mode=True,
        mock_fn=_mock_plan,
    )
    try:
        result = json.loads(raw)
    except Exception as exc:
        raise RuntimeError("Treatment model returned an invalid JSON response.") from exc

    return AgentMessage(
        sender="TreatmentAgent",
        receiver="Orchestrator",
        intent="treatment_plan",
        payload=result,
    )
