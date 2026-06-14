import streamlit as st
import os

from utils.loader import load_pdf
from utils.chunker import chunk_documents
from utils.retriever import (
    build_vector_store,
    load_vector_store,
    vector_store_exists
)
from utils.agent_router import coordinator, get_llm
from config import DATA_DIR, TOP_K

# --------------------------------------------------
# Page Config
# --------------------------------------------------

st.set_page_config(
    page_title="Multi-RAG Book Q&A",
    page_icon="📚",
    layout="wide"
)

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.header("🤖 AI Provider")

provider = st.sidebar.selectbox(
    "Select Provider",
    ["Local Qwen", "Groq", "OpenAI"]
)

api_key = st.sidebar.text_input(
    "API Key (optional)",
    type="password"
)

language = st.sidebar.selectbox(
    "Language",
    ["English", "Telugu"]
)

st.sidebar.divider()

st.sidebar.title("⚙️ Settings")

top_k = st.sidebar.slider(
    "Number of chunks to retrieve (k)",
    1,
    10,
    TOP_K
)

validate_answers = st.sidebar.checkbox(
    "Enable answer validation",
    value=False
)

st.sidebar.divider()

st.sidebar.markdown("### Index Status")

if vector_store_exists():
    st.sidebar.success("Vector store ready ✅")
else:
    st.sidebar.warning("No vector store found ⚠️")

# --------------------------------------------------
# Main UI
# --------------------------------------------------

st.title("📚 Multi-RAG Book Q&A System")

st.caption(
    "Upload a PDF, build an index, and ask questions using Retrieval-Augmented Generation (RAG)."
)

st.info(
    f"Current Provider: {provider} | Language: {language}"
)

tab1, tab2 = st.tabs(
    ["📥 Index Document", "💬 Ask Questions"]
)

# --------------------------------------------------
# TAB 1 - INDEX DOCUMENT
# --------------------------------------------------

with tab1:

    uploaded_file = st.file_uploader(
        "Upload your book (PDF)",
        type=["pdf"]
    )

    if uploaded_file:

        file_path = os.path.join(
            DATA_DIR,
            uploaded_file.name
        )

        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.success(
            f"File saved: {uploaded_file.name}"
        )

        if st.button("🔄 Build / Rebuild Index"):

            status = st.status(
                "Processing document...",
                expanded=True
            )

            status.write(
                "Step 1/3: Loading pages..."
            )

            pages = load_pdf(file_path)

            status.write(
                f"Loaded {len(pages)} pages"
            )

            status.write(
                "Step 2/3: Splitting into chunks..."
            )

            chunks = chunk_documents(pages)

            status.write(
                f"Created {len(chunks)} chunks"
            )

            status.write(
                "Step 3/3: Building vector store..."
            )

            build_vector_store(chunks)

            status.update(
                label="Indexing complete ✅",
                state="complete"
            )

            st.success(
                "Document indexed successfully. Go to 'Ask Questions' tab."
            )

# --------------------------------------------------
# TAB 2 - ASK QUESTIONS
# --------------------------------------------------

with tab2:

    if not vector_store_exists():

        st.info(
            "Please index a document first in the 'Index Document' tab."
        )

    else:

        if "history" not in st.session_state:
            st.session_state.history = []

        query = st.chat_input(
            "Ask a question about the book..."
        )

        if query:

            vectordb = load_vector_store()

            # Local LLM
            llm = get_llm()

            with st.spinner("Thinking..."):

                result = coordinator(
                    vectordb,
                    llm,
                    query,
                    k=top_k,
                    validate=validate_answers
                )

            st.session_state.history.append(
                (query, result)
            )

        for q, result in reversed(
            st.session_state.history
        ):

            with st.chat_message("user"):
                st.write(q)

            with st.chat_message("assistant"):

                st.write(result["answer"])

                if result["validation"]:

                    if "VALID" in result["validation"]:
                        st.caption(
                            "✅ Validation: Answer supported by context"
                        )
                    else:
                        st.caption(
                            f"⚠️ Validation: {result['validation']}"
                        )

                with st.expander("📄 Sources"):

                    for s in result["sources"]:

                        st.markdown(
                            f"**Page {s['page']}** (score: {s['score']})"
                        )

                        st.write(
                            s["snippet"]
                        )

                        st.divider()