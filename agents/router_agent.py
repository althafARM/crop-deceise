"""
Router Agent — Router pattern.

Decides, from the raw user input, which downstream agents the Orchestrator
should invoke (vision analysis, text-only diagnosis, or both), and does a
light urgency classification so the Critic Agent later knows how
cautious to be. Uses the cheap/fast Groq model since this is a simple
classification job, not deep reasoning.
"""
import json

from agents.message_protocol import AgentMessage
from models.model_router import call_model

SYSTEM_PROMPT = (
    "You are a routing classifier for a chilli plant disease assistant. "
    "Given whether an image and/or text description was provided, and the "
    "text itself (if any), respond ONLY with compact JSON: "
    '{"use_vision": true/false, "use_text": true/false, "urgency": "low|medium|high"}. '
    "urgency should be \"high\" only if the text mentions sudden/rapid wilting, "
    "whole-plant collapse, or rapid spread across the field."
)


def _mock_route(has_image: bool, has_text: bool, text: str):
    urgency = "high" if any(w in (text or "").lower() for w in ["sudden", "collapse", "wilt", "dying fast", "spreading fast"]) else "low"
    return json.dumps({"use_vision": has_image, "use_text": has_text, "urgency": urgency})


def route(has_image: bool, text_symptoms: str) -> AgentMessage:
    has_text = bool(text_symptoms and text_symptoms.strip())
    prompt = f"has_image={has_image}, has_text={has_text}, text=\"{text_symptoms or ''}\""

    raw = call_model(
        role="router",
        prompt=prompt,
        system=SYSTEM_PROMPT,
        json_mode=True,
        mock_fn=lambda: _mock_route(has_image, has_text, text_symptoms),
    )
    try:
        decision = json.loads(raw)
    except Exception:
        decision = json.loads(_mock_route(has_image, has_text, text_symptoms))

    return AgentMessage(
        sender="RouterAgent",
        receiver="Orchestrator",
        intent="route_decision",
        payload=decision,
    )
