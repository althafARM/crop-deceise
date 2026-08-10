"""
Diagnosis Agent — ReAct pattern (Thought -> Action -> Observation -> Answer)
combined with Tool-use (the retriever is called as an explicit tool).

Step 1 (Thought/Action): use the combined symptom text as the retrieval
    query and call the RAG retriever tool.
Step 2 (Observation): the retrieved knowledge-base chunks are given back
    to the model as grounding context.
Step 3 (Answer): the model reasons over ONLY the retrieved context (not
    open-ended prior knowledge) to name the most likely disease(s), a
    confidence level, and which retrieved sources it relied on - this
    grounding is what makes it RAG rather than a plain LLM guess.
"""
import json

from agents.message_protocol import AgentMessage
from models.model_router import call_model
from rag.retriever import retrieve

SYSTEM_PROMPT = (
    "You are a plant pathology diagnosis assistant for chilli (Capsicum) crops. "
    "You will be given a farmer's symptom description and several retrieved "
    "reference documents. Base your diagnosis ONLY on the retrieved documents - "
    "if none of them match well, say so honestly instead of guessing. "
    "Respond ONLY with compact JSON: "
    '{"likely_disease": "...", "confidence": "low|medium|high", '
    '"reasoning": "1-3 sentences", "sources_used": ["doc1.md", ...]}'
)


def _mock_diagnosis(chunks):
    top = chunks[0] if chunks else None
    return json.dumps({
        "likely_disease": (top["source"].replace(".md", "").replace("_", " ").title() if top else "Unknown"),
        "confidence": "low",
        "reasoning": "[DEMO MODE - no OpenRouter API key set] Showing the top RAG match without model reasoning.",
        "sources_used": [top["source"]] if top else [],
    })


def diagnose(symptom_text: str, k: int = 3) -> AgentMessage:
    # --- Thought: I need grounding evidence before diagnosing ---
    # --- Action: retrieve(symptom_text) ---
    chunks = retrieve(symptom_text, k=k)

    # --- Observation: retrieved chunks become context for the Answer step ---
    context = "\n\n".join(f"[{c['source']}] {c['text']}" for c in chunks)
    prompt = (
        f"Farmer's symptom description:\n{symptom_text}\n\n"
        f"Retrieved reference documents:\n{context}\n\n"
        "Diagnose the most likely disease based only on the above."
    )

    raw = call_model(
        role="diagnosis",
        prompt=prompt,
        system=SYSTEM_PROMPT,
        # GPT-4o mini supports OpenAI-compatible JSON mode, which guarantees
        # the response can be parsed into the diagnosis payload.
        json_mode=True,
        mock_fn=lambda: _mock_diagnosis(chunks),
    )
    try:
        result = json.loads(raw)
    except Exception as exc:
        raise RuntimeError("Diagnosis model returned an invalid JSON response.") from exc

    result["retrieved_chunks"] = chunks  # keep full evidence for the UI + critic agent

    return AgentMessage(
        sender="DiagnosisAgent",
        receiver="Orchestrator",
        intent="diagnosis_result",
        payload=result,
    )
