# Hong Kong Student Policy AI Assistant (RAG Knowledge Base)

> **An audit-ready, citation-enforced Retrieval-Augmented Generation (RAG) assistant for Hong Kong university students to query academic, visa, and campus policy documents with verifiable verbatim excerpts.**
>
> **面向香港高校学生的可溯源 RAG 政策问答助手：支持本地文档向量检索与强制原文引用输出（Citations & Excerpts），显著降低大模型幻觉。**

[![Python](https://img.shields.io/badge/Python-3.10+-1B365D?style=for-the-badge)](#tech-stack--技术栈)
[![RAG Stack](https://img.shields.io/badge/LangChain%20%7C%20FAISS%20%7C%20Groq-2B4C7E?style=for-the-badge)](#architecture--系统架构)
[![Focus](https://img.shields.io/badge/Design-Auditability%20%26%20Zero%20Guesswork-16A34A?style=for-the-badge)](#anti-hallucination--citation-design--防幻觉与溯源设计)

---

## 1. Problem Statement | 业务痛点

Non-local and postgraduate students in Hong Kong routinely navigate lengthy handbooks and official circulars covering course registration, academic integrity, student visa/NOL conditions, and graduation rules.

- **Information Fragmentation (文档分散冗长)**: Key policies are scattered across multi-page PDFs, Markdown handbooks, and plain-text notices.
- **Zero Tolerance for Hallucination (政策场景容错率极低)**: Standard LLM chatbots frequently fabricate dates, credit requirements, or visa clauses when asked about specific institutional rules.
- **Verification Friction (人工复核成本高)**: Even when an LLM gives a plausible answer, students still need to locate the exact source file and paragraph to trust it.

---

## 2. Architecture | 系统架构

The assistant implements a transparent, local-first **RAG pipeline** with mandatory source grounding:

```mermaid
flowchart LR
    DOCS["Policy Documents<br/>(PDF / Markdown / TXT)"] -->|"1. Load & Chunk"| SPLIT["Text Splitter<br/>(LangChain)"]
    SPLIT -->|"2. Local Embedding"| EMB["Sentence Transformers"]
    EMB -->|"3. Local Vector Index"| FAISS["FAISS Vector Store"]

    Q["Student Query<br/>(Streamlit UI)"] -->|"4. Query Embedding"| FAISS
    FAISS -->|"5. Top-K Relevant Chunks<br/>+ Source Metadata"| PROMPT["Grounded Prompt Builder<br/>(Strict Context-Only Rules)"]
    PROMPT -->|"6. Low-Latency Inference"| GROQ["Groq API (LLM)"]
    GROQ -->|"7. Synthesised Answer<br/>+ Mandatory Source File<br/>+ Verbatim Excerpts"| UI["Streamlit Response View"]
```

---

## 3. Anti-Hallucination & Citation Design | 防幻觉与溯源设计

Drawing inspiration from **AI ethics, governance, and financial-grade auditability** standards (reinforced by HKBU MScAIB industry visits to **HKMA** and **Bloomberg**), the pipeline enforces three guardrails:

1. **Strict Context-Grounded Generation (严格上下文约束)**: The LLM prompt instructs the model to answer *solely* from retrieved FAISS chunks and explicitly state when the uploaded policy corpus does not contain sufficient evidence.
2. **Mandatory Citations & Verbatim Excerpts (强制文件名 + 原文摘录)**: Every generated response surfaces the exact **source filename** alongside the **verbatim retrieved text excerpts**, allowing users to verify answers in seconds rather than blindly trusting generated prose.
3. **Local Indexing Privacy (本地切片与检索)**: Document ingestion, chunking, embedding (Sentence Transformers), and FAISS vector indexing run locally, keeping institutional or personal files under user control.

---

## 4. Key Features | 核心功能

- **Multi-Format Ingestion**: Supports `.pdf`, `.md`, and `.txt` policy documents with metadata preservation (filename and chunk source).
- **Local Semantic Search**: Uses `Sentence Transformers` + `FAISS` for fast, offline semantic retrieval without paid vector database dependencies.
- **Fast Grounded Q&A**: Uses **Groq API** for responsive low-latency synthesis over retrieved contexts.
- **Interactive Verification UI**: Built with **Streamlit**, presenting the synthesised answer directly alongside expandable **Citations & Excerpts**.

---

## 5. Tech Stack | 技术栈

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Orchestration** | Python, LangChain | Document loading, text chunking, retrieval chain |
| **Embeddings & Vector Store** | Sentence Transformers, FAISS | Local dense vector encoding & similarity search |
| **LLM Inference** | Groq API | Low-latency context-grounded answer generation |
| **Frontend UI** | Streamlit | Document upload, chat interface, citation & excerpt display |

---

## 6. Governance & Business Transferability | 合规价值与商业迁移性

While built as an individual prototype for Hong Kong university policy Q&A (Sep 2026), the **"Retrieve → Ground → Cite Verbatim Excerpts"** pattern directly transfers to enterprise use cases in Hong Kong:

- **Financial & Regulatory Compliance Q&A**: Internal policy lookups where every AI statement must trace back to an auditable clause.
- **HR & Operations Knowledge Assistants**: Onboarding and SOP bots for fast-growing HKSTP / Cyberport startups and cross-border teams.

---

## 7. Author | 项目作者

- **Linhao Fu (付林皓)** — MSc in Artificial Intelligence for Business (Technical Track), HKBU
- **GitHub**: [github.com/FLh1111](https://github.com/FLh1111) | **Email**: `flh6128@gmail.com`
