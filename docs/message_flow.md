# Agent-to-Agent Message Flow

```mermaid
sequenceDiagram
    participant U as User (Streamlit UI)
    participant O as Orchestrator
    participant R as RouterAgent (Groq 8B)
    participant V as VisionAgent (OpenRouter, vision model)
    participant D as DiagnosisAgent (OpenRouter, Claude 3.5 Haiku)
    participant T as RAG Retriever (FAISS)
    participant P as TreatmentAgent (Groq 70B)
    participant C as CriticAgent (OpenRouter, GPT-4o-mini)

    U->>O: photo + text symptoms
    O->>R: AgentMessage(intent="classify_input")
    R-->>O: AgentMessage(intent="route_decision")
    alt image provided and route says use_vision
        O->>V: AgentMessage(intent="analyze_image")
        V-->>O: AgentMessage(intent="symptom_extracted")
    end
    O->>D: AgentMessage(intent="diagnose", symptoms)
    D->>T: retrieve(query=symptoms, k=3)
    T-->>D: top-k knowledge base chunks
    D-->>O: AgentMessage(intent="diagnosis_result")
    O->>P: AgentMessage(intent="plan_treatment", diagnosis)
    P-->>O: AgentMessage(intent="treatment_plan")
    O->>C: AgentMessage(intent="review", diagnosis, plan)
    C-->>O: AgentMessage(intent="review_result")
    O-->>U: final diagnosis + treatment + review + full trace
```

Every arrow between agents is a structured `AgentMessage` object
(`agents/message_protocol.py`) carrying `sender`, `receiver`, `intent`,
a JSON `payload`, and a shared `trace_id` so the whole conversation for one
request can be reconstructed - this is what the Streamlit app shows in the
"Agent-to-agent message trace" expander.
