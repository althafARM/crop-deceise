"""
Orchestrator — Orchestrator-Worker pattern.

The Orchestrator itself does no diagnosis reasoning. It only:
  1. Sends the input to the Router Agent worker to decide the path.
  2. Dispatches to the Vision Agent worker if an image should be analyzed.
  3. Dispatches to the Diagnosis Agent worker (which itself uses the ReAct +
     tool-use pattern internally).
  4. Dispatches to the Treatment Agent worker (planning pattern).
  5. Dispatches to the Critic Agent worker (reflection pattern).
  6. Assembles the final structured result for the UI, keeping the full
     AgentMessage trace for transparency.

Every hop between the Orchestrator and a worker agent is an AgentMessage,
satisfying the agent-to-agent structured communication requirement (4b).
"""
from typing import Optional

from agents import router_agent, vision_agent, diagnosis_agent, treatment_agent, critic_agent
from agents.message_protocol import AgentMessage


def run(image_bytes: Optional[bytes], text_symptoms: Optional[str]) -> dict:
    trace: list[AgentMessage] = []

    # 1. Router
    route_msg = router_agent.route(has_image=image_bytes is not None, text_symptoms=text_symptoms or "")
    trace.append(route_msg)
    decision = route_msg.payload

    combined_symptoms = (text_symptoms or "").strip()

    # 2. Vision worker (optional)
    if image_bytes is not None and decision.get("use_vision", True):
        vision_msg = vision_agent.analyze(image_bytes)
        trace.append(vision_msg)
        vis_desc = vision_msg.payload.get("symptom_description", "")
        combined_symptoms = (combined_symptoms + " " + vis_desc).strip()

    if not combined_symptoms:
        return {
            "error": "No usable symptoms - please upload a photo and/or describe what you see.",
            "trace": [m.to_dict() for m in trace],
        }

    # 3. Diagnosis worker (ReAct + RAG tool-use internally)
    diag_msg = diagnosis_agent.diagnose(combined_symptoms)
    trace.append(diag_msg)

    # 4. Treatment worker (planning/decomposition)
    treat_msg = treatment_agent.plan(diag_msg.payload)
    trace.append(treat_msg)

    # 5. Critic worker (reflection/self-critique, independent model)
    critic_msg = critic_agent.review(diag_msg.payload, treat_msg.payload)
    trace.append(critic_msg)

    return {
        "combined_symptoms": combined_symptoms,
        "urgency": decision.get("urgency", "low"),
        "diagnosis": diag_msg.payload,
        "treatment": treat_msg.payload,
        "review": critic_msg.payload,
        "trace": [m.to_dict() for m in trace],
    }
