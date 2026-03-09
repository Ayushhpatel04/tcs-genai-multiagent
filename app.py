"""
app.py
Streamlit-based chat UI for the GenAI Multi-Agent Customer Support System.
"""

import os
import tempfile
import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from agents.orchestrator import create_orchestrator
from agents.rag_agent import process_pdf, clear_index

load_dotenv()

# ── Page Configuration ─────────────────────────────────────────────
st.set_page_config(
    page_title="Customer Support AI Agent",
    page_icon="🤖",
    layout="wide"
)

# ── Custom Styling ─────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1E3A5F;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #6B7280;
        margin-bottom: 2rem;
    }
    .agent-badge-sql {
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .agent-badge-rag {
        background-color: #D1FAE5;
        color: #065F46;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ── Initialize LLM & Orchestrator ─────────────────────────────────
@st.cache_resource
def init_system():
    """Initialize the LLM and LangGraph orchestrator."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        return None, None

    llm = ChatGroq(
        model_name="llama-3.3-70b-versatile",
        temperature=0,
        api_key=api_key
    )
    orchestrator = create_orchestrator(llm)
    return llm, orchestrator


llm, orchestrator = init_system()

# ── Sidebar ────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=60)
    st.markdown("### 📁 Document Management")
    st.markdown("Upload company policy PDFs to enable document-based Q&A.")

    uploaded_file = st.file_uploader(
        "Upload Policy PDF",
        type=["pdf"],
        help="Upload company policy documents for the RAG agent"
    )

    if uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name

        with st.spinner("Processing document..."):
            num_chunks = process_pdf(tmp_path)
            os.unlink(tmp_path)

        if num_chunks > 0:
            st.success(f"✅ Processed: {num_chunks} chunks indexed")
        else:
            st.error("❌ Could not extract text from PDF")

    st.markdown("---")

    if st.button("🗑️ Clear Document Index", use_container_width=True):
        if clear_index():
            st.success("Document index cleared!")
        else:
            st.info("No index to clear.")

    st.markdown("---")
    st.markdown("### 💡 Example Queries")
    st.markdown("""
    **Customer Data (SQL):**
    - "Give me Ema's profile and tickets"
    - "Show all high priority tickets"
    - "How many active customers?"

    **Policy Documents (RAG):**
    - "What is the refund policy?"
    - "Explain the cancellation process"
    - "What are the support hours?"
    """)

    st.markdown("---")
    st.markdown(
        "<small>Powered by LangChain, LangGraph & Groq</small>",
        unsafe_allow_html=True
    )

# ── Main Chat Interface ───────────────────────────────────────────
st.markdown('<div class="main-header">🤖 Customer Support AI Agent</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Multi-Agent System — Ask about customer data or company policies</div>',
    unsafe_allow_html=True
)

# API key check
if not llm:
    st.error(
        "⚠️ GROQ_API_KEY not found. Please add your Groq API key to the `.env` file."
    )
    st.code("GROQ_API_KEY=your_actual_key_here", language="text")
    st.stop()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if "agent_type" in message and message["role"] == "assistant":
            badge = message["agent_type"]
            badge_class = "agent-badge-sql" if badge == "sql" else "agent-badge-rag"
            label = "📊 SQL Agent" if badge == "sql" else "📄 RAG Agent"
            st.markdown(
                f'<span class="{badge_class}">{label}</span>',
                unsafe_allow_html=True
            )
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me about customers or company policies..."):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Generate response using orchestrator
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = orchestrator.invoke({
                "question": prompt,
                "agent_type": "",
                "response": ""
            })

            agent_type = result.get("agent_type", "unknown")
            response = result.get("response", "I'm sorry, I couldn't process that query.")

            # Show agent badge
            badge_class = "agent-badge-sql" if agent_type == "sql" else "agent-badge-rag"
            label = "📊 SQL Agent" if agent_type == "sql" else "📄 RAG Agent"
            st.markdown(
                f'<span class="{badge_class}">{label}</span>',
                unsafe_allow_html=True
            )
            st.markdown(response)

    # Save to history
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "agent_type": agent_type
    })
