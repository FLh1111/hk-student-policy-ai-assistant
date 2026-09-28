from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from rag_core import answer, build_knowledge_base, retrieve

load_dotenv()

st.set_page_config(page_title="HK Student Policy AI Assistant", page_icon="🎓", layout="wide")
st.title("Hong Kong Student Policy AI Assistant")
st.caption("Ask grounded questions about uploaded documents. Every answer includes its retrieved source passages.")

if "knowledge_base" not in st.session_state:
    st.session_state.knowledge_base = None
if "history" not in st.session_state:
    st.session_state.history = []

uploads = st.file_uploader("Upload policy documents", type=["pdf", "md", "txt"], accept_multiple_files=True)

if st.button("Build knowledge base", type="primary", disabled=not uploads):
    with tempfile.TemporaryDirectory() as temp_dir:
        paths = []
        for upload in uploads or []:
            path = Path(temp_dir) / upload.name
            path.write_bytes(upload.getvalue())
            paths.append(path)
        with st.spinner("Reading documents and creating embeddings..."):
            st.session_state.knowledge_base = build_knowledge_base(paths)
            st.session_state.history = []
    st.success(f"Knowledge base ready with {len(st.session_state.knowledge_base.chunks)} passages.")

for item in st.session_state.history:
    with st.chat_message("user"):
        st.write(item["question"])
    with st.chat_message("assistant"):
        st.write(item["answer"])
        with st.expander("Retrieved source passages"):
            for number, (chunk, score) in enumerate(item["matches"], start=1):
                st.markdown(f"**[{number}] {chunk.source}** - relevance {score:.2f}")
                st.write(chunk.text)

question = st.chat_input("Ask about the uploaded documents")
if question:
    if not st.session_state.knowledge_base:
        st.warning("Upload documents and build the knowledge base first.")
    else:
        matches = retrieve(st.session_state.knowledge_base, question)
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Generating a grounded answer..."):
                try:
                    response = answer(question, matches)
                    st.write(response)
                except RuntimeError as error:
                    st.error(str(error))
                    response = "Set a Groq API key to generate an answer."
            with st.expander("Retrieved source passages"):
                for number, (chunk, score) in enumerate(matches, start=1):
                    st.markdown(f"**[{number}] {chunk.source}** - relevance {score:.2f}")
                    st.write(chunk.text)
        st.session_state.history.append({"question": question, "answer": response, "matches": matches})
