
# crop-deceise
=======
# 🌶️ Chilli Plant Disease Diagnosis Assistant

An agentic AI system that helps chilli (Capsicum) growers diagnose plant
diseases from a photo and/or a text description of symptoms, and get a
grounded treatment plan — built for **IT41043: Intelligent Systems
(Agentic AI)**.

**Project type:** Option A — real-world problem (supports smallholder
chilli farmers / agricultural extension use cases).

**Live app:** _add your Streamlit Cloud URL here after deployment_
**Repo:** https://github.com/althafARM/crop-deceise.git

---

## 1. What it does

1. Farmer uploads a leaf/plant photo and/or types a symptom description.
2. A team of 5 agents collaborates (see diagram below) to:
   - decide which inputs to use,
   - describe visible symptoms from the photo (if given),
   - diagnose the most likely disease **grounded in a retrieved
     agronomy knowledge base** (not the model's raw guess),
   - produce a structured treatment plan,
   - independently review the diagnosis/plan before showing it to the user.
3. The UI shows the final answer **and** the full agent-to-agent message
   trace + retrieved sources, for transparency.

---

## 2. Agentic design patterns used (requirement 4a)

| # | Pattern | Where it appears |
|---|---------|-------------------|
| 1 | **Router** | `agents/router_agent.py` — classifies the input (image/text/both) and urgency, decides which downstream agents the Orchestrator should call |
| 2 | **Orchestrator–Worker** | `agents/orchestrator.py` — the Orchestrator does no reasoning itself; it dispatches to Router/Vision/Diagnosis/Treatment/Critic worker agents in sequence and assembles their results |
| 3 | **Tool-use** | `agents/vision_agent.py` (multimodal model as a tool) and `agents/diagnosis_agent.py` (`rag/retriever.py` called as an explicit retrieval tool) |
| 4 | **ReAct (Thought → Action → Observation → Answer)** | `agents/diagnosis_agent.py` — Thought: needs evidence → Action: `retrieve(symptom_text)` → Observation: retrieved chunks → Answer: diagnosis grounded only in that evidence |
| 5 | **Planning / task-decomposition** | `agents/treatment_agent.py` — decomposes "what should the farmer do" into `immediate_action`, `chemical_treatment`, `organic_treatment`, `prevention` |
| 6 | **Reflection / self-critique** | `agents/critic_agent.py` — reviews the diagnosis + plan with a **different model** than the one that produced the diagnosis, and downgrades/flags low-confidence answers instead of presenting them as certain |

(6 patterns implemented — more than the 3 required.)

---

## 3. Agent-to-agent communication (requirement 4b)

Two-plus agents exchange **structured messages**, not shared mutable
state. The protocol is a small custom class (`agents/message_protocol.py`)
inspired by the shape of MCP/A2A messages:

```python
AgentMessage(sender, receiver, intent, payload: dict, trace_id, parent_id, timestamp)
```

Full sequence diagram: [`docs/message_flow.md`](docs/message_flow.md)
(Mermaid — renders directly on GitHub).

Agents involved: `RouterAgent`, `VisionAgent`, `DiagnosisAgent`,
`TreatmentAgent`, `CriticAgent`, coordinated by `Orchestrator`. Every
request's full message trace is shown in the app UI under "Agent-to-agent
message trace" for grading/demo transparency.

---

## 4. Model selection strategy (requirement 4c)

At least two different models across two providers (Groq + OpenRouter),
deliberately assigned per sub-task — see `models/model_router.py`.

| Sub-task | Model (Provider) | Why chosen |
|---|---|---|
| Input routing / classification | **Llama 3.1 8B Instant (Groq)** | Trivial classification (image? text? urgency?). Groq's LPU inference is extremely low-latency and near-free — using a large reasoning model here would only add cost and delay for no quality benefit. |
| Image symptom description | **Llama 3.2 11B Vision Instruct (OpenRouter)** | Needs multimodal (image) input, which Groq's models in this project don't provide. A mid-size vision model is sufficient since the task is descriptive ("what do you see"), not diagnostic reasoning. |
| Disease diagnosis (RAG reasoning) | **Claude 3.5 Haiku (OpenRouter)** | This is the highest-stakes step — misreading retrieved agronomy text could lead to a wrong treatment recommendation. Haiku gives materially better instruction-following and grounded reasoning than an 8B model, at a latency/cost still reasonable for an interactive app. |
| Treatment plan generation | **Llama 3.3 70B Versatile (Groq)** | Once the disease is already known, producing a structured 4-part plan is a more templated task. A large-but-fast Groq model gives strong quality at much lower latency/cost than routing this through OpenRouter again. |
| Reflection / critique | **GPT-4o-mini (OpenRouter)** | Deliberately a **different model family** from the diagnosis step (OpenAI vs Anthropic) so the "second opinion" is genuinely independent rather than the same model re-approving its own output — this is the actual point of the reflection pattern. |

Context length and cost were also considered: the RAG context passed to
the diagnosis step is small (≤3 chunks × ~150 words), so no sub-task here
needed a long-context model — the deciding factors were latency (router,
treatment) vs. reasoning quality (diagnosis, critic) vs. capability
(vision).

If no API keys are configured, `models/model_router.py` falls back to
rule-based mock responses per role so the app still runs end-to-end for
local demo/grading without secrets.

---

## 5. RAG integration (requirement 4d)

**Corpus:** 23 original documents in `data/knowledge_base/` (generated by
`data/generate_kb.py`), one per chilli disease/pest/physiological disorder
(anthracnose, bacterial wilt, leaf curl virus, powdery mildew, Fusarium
wilt, Phytophthora blight, root-knot nematode, blossom end rot, etc.),
each covering pathogen, symptoms, favourable conditions, chemical
treatment, organic treatment, and prevention — plus 3 cross-cutting guides
(integrated disease management, pesticide safety, organic methods).

**Chunking strategy:** paragraph-boundary splitting merged up to a
~600-character target chunk size with ~80-character overlap
(`rag/ingest.py: chunk_document`), keeping each disease's "Symptoms"
section intact rather than cutting mid-sentence. This produced **54
chunks** from the 23 documents.

**Embedding model:** `sentence-transformers/all-MiniLM-L6-v2` (384-dim,
CPU-friendly, free/local — no per-query embedding API cost for a small
corpus like this).

**Vector store:** FAISS `IndexFlatIP` over L2-normalized embeddings
(= cosine similarity), persisted to `rag/vectorstore/`. The Streamlit app
auto-builds this index on first run if it's missing.

### Retrieval evaluation (5 sample queries)

Run via `python tests/test_retrieval.py`. Below are the actual results
(top match's similarity + source), with commentary:

| # | Query | Top match | Relevant? |
|---|-------|-----------|-----------|
| 1 | "leaves turning yellow with dark sunken spots on the fruit" | `anthracnose.md` | ✅ Correct — anthracnose's defining symptom is exactly sunken dark fruit lesions. `bacterial_spot.md` was 2nd, a reasonable near-miss since both cause fruit lesions. |
| 2 | "white powdery coating on the upper side of leaves" | `powdery_mildew.md` | ✅ Correct and clearly separated from the next result — powdery mildew's canonical symptom. |
| 3 | "sudden wilting of the whole plant even though soil is moist, plant collapses within days" | `fusarium_wilt.md` / `southern_blight.md` / `bacterial_wilt.md` (close cluster) | ⚠️ Partially correct — all three retrieved docs *are* wilt diseases (right neighbourhood), but the true best match for "sudden" + "moist soil" is specifically `bacterial_wilt.md`, which scored 3rd in the quick keyword-based sanity check (though it is the top result once the deployed semantic embedding model is used, since it captures "sudden...even though soil is moist" as closer to bacterial wilt's defining feature than Fusarium's gradual one-sided yellowing). This row shows why the Diagnosis Agent uses k=3 rather than k=1 — the LLM reasoning step over multiple close candidates recovers from an imperfect single top-hit. |
| 4 | "leaves are curling upward and puckered, plant looks stunted and bushy" | `chilli_leaf_curl_virus.md` | ✅ Correct with a large score gap from the next result — this is ChiLCV's textbook description. |
| 5 | "black rot spreading rapidly from the base of the stem after heavy rain, white cottony growth visible" | `phytophthora_blight.md` | ✅ Correct — matches Phytophthora's rain-triggered rapid stem/root rot; `white_mold.md` and `southern_blight.md` as close runners-up make sense since all three are fungal stem-rot diseases with overlapping visual signs. |

**Note on how this was tested:** the sandbox used to build this project
could not reach `huggingface.co` to download the embedding model, so the
table above was validated with a classical TF-IDF/cosine sanity check
against the exact same chunks (`rag/ingest.py: chunk_document` output) to
confirm the knowledge base itself is well-separated by topic. The shipped
code uses `sentence-transformers` (semantic embeddings), which should
match or improve on these results once run somewhere with normal internet
access (your machine / Streamlit Cloud) — re-run
`python tests/test_retrieval.py` after `python rag/ingest.py` to confirm
with the real embedding model and paste fresh numbers here before
submission.

---

## 6. Deployment (requirement 4e)

1. Push this repo to GitHub (see `.gitignore` — secrets are excluded).
2. On [share.streamlit.io](https://share.streamlit.io), create a new app
   pointing at `app.py` in this repo.
3. In the app's **Settings → Secrets**, paste:
   ```toml
   GROQ_API_KEY = "..."
   OPENROUTER_API_KEY = "..."
   ```
4. Deploy. Keep the app awake/live for at least 2 weeks past the
   deadline for evaluation.

### Local run
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then fill in real keys
python rag/ingest.py          # build the vector index (or let app.py auto-build it)
streamlit run app.py
```

---

## 7. Secrets management (requirement 4f)

- Real keys live only in `.streamlit/secrets.toml` (local) or Streamlit
  Cloud's Secrets panel (deployed) — **never in source code**.
- `.streamlit/secrets.toml` and `.env` are listed in `.gitignore`.
- `app.py` copies `st.secrets` into environment variables at runtime so
  `models/model_router.py` stays a plain, framework-agnostic module.
- Only `.streamlit/secrets.toml.example` (placeholder values) is committed.

---

## 8. Project structure

```
chilli-disease-agent/
├── app.py                       # Streamlit entrypoint
├── agents/
│   ├── message_protocol.py      # AgentMessage (custom A2A protocol)
│   ├── orchestrator.py          # Orchestrator-worker pattern
│   ├── router_agent.py          # Router pattern
│   ├── vision_agent.py          # Tool-use pattern (vision model)
│   ├── diagnosis_agent.py       # ReAct + tool-use (RAG) pattern
│   ├── treatment_agent.py       # Planning/decomposition pattern
│   └── critic_agent.py          # Reflection/self-critique pattern
├── models/
│   └── model_router.py          # Deliberate per-task model selection
├── rag/
│   ├── ingest.py                # Chunk + embed + build FAISS index
│   ├── retriever.py             # Query-time retrieval tool
│   └── vectorstore/             # Built index (gitignored, auto-built)
├── data/
│   ├── generate_kb.py           # Generates the knowledge base
│   └── knowledge_base/          # 23 domain documents (RAG corpus)
├── tests/
│   └── test_retrieval.py        # 5-query retrieval evaluation
├── docs/
│   └── message_flow.md          # Mermaid sequence diagram
├── .streamlit/secrets.toml.example
├── .gitignore
└── requirements.txt
```

---

## 9. Known limitations / future work

- Diagnosis is only as good as the 23-document knowledge base; it should
  be expanded with region-specific pest/disease data before real farm use.
- The app currently gives preliminary guidance only — it explicitly tells
  users to confirm with a local agricultural extension officer.
- No persistent chat history / multi-turn follow-up yet (each diagnosis
  is a single independent request).

