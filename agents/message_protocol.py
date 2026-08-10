"""
Lightweight agent-to-agent (A2A) message protocol.

Every agent in this system communicates ONLY through AgentMessage objects,
never through direct shared mutable state. This satisfies the assignment's
"agent-to-agent communication with structured messages" requirement (4b)
using a simple protocol inspired by the shape of MCP/A2A messages
(sender, receiver, intent, structured payload, trace id) without pulling
in a heavy framework.

Message flow for one diagnosis request (see docs/message_flow.md for the
sequence diagram):

    User -> Orchestrator
    Orchestrator -> RouterAgent        (intent="classify_input")
    RouterAgent -> Orchestrator        (intent="route_decision")
    Orchestrator -> VisionAgent        (intent="analyze_image")      [optional]
    VisionAgent -> Orchestrator        (intent="symptom_extracted")
    Orchestrator -> DiagnosisAgent     (intent="diagnose")
    DiagnosisAgent -> RAGTool          (intent="retrieve")
    RAGTool -> DiagnosisAgent          (intent="retrieved_chunks")
    DiagnosisAgent -> Orchestrator     (intent="diagnosis_result")
    Orchestrator -> TreatmentAgent     (intent="plan_treatment")
    TreatmentAgent -> Orchestrator     (intent="treatment_plan")
    Orchestrator -> CriticAgent        (intent="review")
    CriticAgent -> Orchestrator        (intent="review_result")
    Orchestrator -> User               (final combined answer)
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional
import uuid


@dataclass
class AgentMessage:
    sender: str
    receiver: str
    intent: str
    payload: Dict[str, Any] = field(default_factory=dict)
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    parent_id: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "intent": self.intent,
            "payload": self.payload,
            "trace_id": self.trace_id,
            "parent_id": self.parent_id,
            "timestamp": self.timestamp,
        }

    def reply(self, sender: str, intent: str, payload: Dict[str, Any]) -> "AgentMessage":
        """Build a reply message that keeps the same trace_id and links parent_id."""
        return AgentMessage(
            sender=sender,
            receiver=self.sender,
            intent=intent,
            payload=payload,
            trace_id=self.trace_id,
            parent_id=self.trace_id,
        )
