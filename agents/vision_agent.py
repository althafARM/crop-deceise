"""
Vision Agent — Tool-use pattern (the tool here is a multimodal LLM call).

Takes the uploaded leaf/plant photo and produces a plain-language symptom
description that the Diagnosis Agent can reason over alongside (or instead
of) the farmer's own text description. Uses an OpenRouter vision-capable
model since Groq's catalogue in this project is text-only.
"""
from agents.message_protocol import AgentMessage
from models.model_router import call_model

SYSTEM_PROMPT = (
    "You are an agricultural vision assistant. Look at the photo of a chilli "
    "(pepper) plant/leaf/fruit and describe ONLY what you visually observe: "
    "leaf colour changes, spots (shape/colour/pattern), curling or wilting, "
    "lesions on stem or fruit, powdery/fuzzy growth, insect presence, etc. "
    "Do not diagnose a disease name yourself - just describe symptoms in "
    "plain language in 2-4 sentences, for another agent to diagnose."
)


def _mock_vision():
    return (
        "[DEMO MODE - no OpenRouter API key set] Unable to analyze the image. "
        "Please also describe the symptoms in the text box for a text-based diagnosis."
    )


def analyze(image_bytes: bytes) -> AgentMessage:
    description = call_model(
        role="vision",
        prompt="Describe the visible symptoms on this chilli plant photo.",
        system=SYSTEM_PROMPT,
        image_bytes=image_bytes,
        mock_fn=_mock_vision,
    )
    return AgentMessage(
        sender="VisionAgent",
        receiver="Orchestrator",
        intent="symptom_extracted",
        payload={"symptom_description": description.strip()},
    )
