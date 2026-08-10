"""
Streamlit entrypoint: Chilli Plant Disease Diagnosis Assistant.

Deploy this file on Streamlit Community Cloud. Reads GROQ_API_KEY and
OPENROUTER_API_KEY from st.secrets (or environment variables) - see
.streamlit/secrets.toml.example.
"""
import os
import sys

import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))

try:
    secrets = st.secrets
except Exception:
    secrets = {}


for key in ("GROQ_API_KEY", "OPENROUTER_API_KEY"):
    if key in secrets and not os.environ.get(key):
        os.environ[key] = secrets[key]

from agents.orchestrator import run  
from rag.ingest import build_index, INDEX_PATH, CHUNKS_PATH

st.set_page_config(page_title="Chilli Disease Assistant", page_icon="🌶️", layout="centered")

if not (os.path.exists(INDEX_PATH) and os.path.exists(CHUNKS_PATH)):
    with st.spinner("First run: building the RAG vector index from the knowledge base..."):
        build_index()

st.title("🌶️ Chilli Plant Disease Diagnosis Assistant")
st.caption(
    "A multi-agent, RAG-grounded assistant for chilli (Capsicum) growers. "
    "Upload a photo and/or describe what you see - a team of agents will "
    "diagnose the likely disease and suggest a treatment plan."
)

groq_api_key = st.secrets.get("GROQ_API_KEY")
openrouter_api_key = st.secrets.get("OPENROUTER_API_KEY")

if not groq_api_key or not openrouter_api_key:
    st.error(
        "API keys missing. Configure GROQ_API_KEY and OPENROUTER_API_KEY in .streamlit/secrets.toml"
    )
    st.stop()

col1, col2 = st.columns(2)
with col1:
    uploaded_image = st.file_uploader("Upload a leaf/plant photo", type=["jpg", "jpeg", "png"])
with col2:
    text_symptoms = st.text_area(
        "Describe what you see (optional if photo provided)",
        placeholder="e.g. leaves curling upward, yellow patches, sudden wilting...",
        height=150,
    )

if st.button("Diagnose", type="primary", use_container_width=True):
    if not uploaded_image and not text_symptoms.strip():
        st.warning("Please upload a photo and/or enter a symptom description.")
    else:
        image_bytes = uploaded_image.read() if uploaded_image else None
        if uploaded_image:
            st.image(uploaded_image, caption="Uploaded photo", use_container_width=False)

        with st.spinner("Agents are working: routing → vision → diagnosis (RAG) → treatment → review..."):
            result = run(image_bytes=image_bytes, text_symptoms=text_symptoms)

        if "error" in result:
            st.error(result["error"])
        else:
            diag = result["diagnosis"]
            treat = result["treatment"]
            review = result["review"]

            urgency_color = {"high": "🔴", "medium": "🟠", "low": "🟢"}.get(result.get("urgency", "low"), "🟢")
            st.subheader(f"{urgency_color} Diagnosis: {diag.get('likely_disease', 'Unknown')}")
            st.write(f"**Confidence:** {diag.get('confidence', 'unknown')}")
            st.write(diag.get("reasoning", ""))

            if not review.get("approved", True):
                st.warning(review.get("final_note", ""))
            else:
                st.success(review.get("final_note", ""))

            st.markdown("### 🩹 Treatment Plan")
            st.markdown(f"**Immediate action:** {treat.get('immediate_action', '')}")
            st.markdown(f"**Chemical treatment:** {treat.get('chemical_treatment', '')}")
            st.markdown(f"**Organic/cultural treatment:** {treat.get('organic_treatment', '')}")
            st.markdown(f"**Prevention:** {treat.get('prevention', '')}")

            with st.expander("📚 Retrieved knowledge-base sources (RAG evidence)"):
                for c in diag.get("retrieved_chunks", []):
                    st.markdown(f"**{c['source']}** (similarity: {c['score']:.2f})")
                    st.caption(c["text"])


st.divider()

