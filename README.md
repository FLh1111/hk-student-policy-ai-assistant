# Hong Kong Student Policy AI Assistant

A Retrieval-Augmented Generation (RAG) assistant that answers questions about university policies, course information, and Hong Kong internship guidance from documents supplied by the user.

## What it does

1. Accepts PDF, Markdown, and plain-text policy documents.
2. Extracts text and splits it into overlapping chunks.
3. Creates local embeddings with `all-MiniLM-L6-v2` and stores them in an in-memory FAISS index.
4. Retrieves the most relevant source passages for each question.
5. Uses Groq to generate an answer grounded only in those passages.
6. Shows the source file and matching excerpts beneath every answer.

## Stack

- Python and Streamlit
- LangChain text splitters
- Sentence Transformers and FAISS
- Groq API
- PyPDF

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add a Groq API key to `.env`:

```text
GROQ_API_KEY=your_key_here
GROQ_MODEL=qwen/qwen3.8-27b
```

Run the app:

```bash
streamlit run app.py
```

Then open the local address shown in the terminal, upload documents, click **Build knowledge base**, and ask a question.

## Demo questions

- What are the eligibility requirements for this internship?
- Which document describes the application deadline?
- Summarise the policy on course registration.

## Project structure

```text
.
├── app.py
├── rag_core.py
├── document_loader.py
├── tests/test_rag_core.py
├── sample_docs/internship_policy.md
├── requirements.txt
└── .env.example
```

## How to make this your own

Use real HKBU and Hong Kong internship guidance that you are allowed to upload. Extend the app with source filtering, chat history, a persistent index, or an evaluation set. In your own GitHub repository, write a README in your own words and explain every design choice you keep.
