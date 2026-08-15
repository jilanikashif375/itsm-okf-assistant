# ITSM OKF Enterprise Assistant — Architecture

## 1. Overview

The ITSM OKF Enterprise Assistant is a **local-first, Retrieval-Augmented Generation (RAG)** system designed for IT Service Management operations. It ingests an internal Operational Knowledge Framework (OKF) — a structured collection of markdown documents — indexes them using hybrid vector+keyword search, expands results through a lightweight knowledge graph, and routes user queries to specialised LLM skill modules (Q&A, root-cause analysis, resolution recommendation, executive summary).

All inference runs locally via **Ollama** (no cloud API keys required). The orchestration framework is **DSPy**, providing declarative prompt signatures and module composition.

---

## 2. High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          app.py (CLI)                               │
│                         ┌──────────┐                                │
│                         │ ITSMAgent│                                │
│                         └────┬─────┘                                │
│           ┌──────────────────┼──────────────────┐                   │
│           │                  │                  │                    │
│    ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐            │
│    │ SkillRouter │   │  Memory     │   │  Confidence │            │
│    │  (routing)  │   │  (history)  │   │   (scoring) │            │
│    └──────┬──────┘   └─────────────┘   └─────────────┘            │
│           │                                                         │
│    ┌──────▼──────────────────────────────────┐                     │
│    │         HybridRetriever                  │                     │
│    │  ┌────────────┐  ┌──────────┐  ┌──────┐ │                     │
│    │  │FAISSRetriever│ │BM25Retriever│ │ RRF │ │                     │
│    │  │ (dense)     │  │ (sparse)  │  │fusion│ │                     │
│    │  └────────────┘  └──────────┘  └──────┘ │                     │
│    └──────────────────┬───────────────────────┘                     │
│                       │                                             │
│    ┌──────────────────▼───────────────────────┐                     │
│    │            OKFGraph                      │                     │
│    │       (knowledge graph expansion)        │                     │
│    └──────────────────┬───────────────────────┘                     │
│                       │                                             │
│    ┌──────────────────▼───────────────────────┐                     │
│    │              Skills Layer                 │                     │
│    │  ┌──────────┐ ┌──────────┐ ┌──────────┐  │                     │
│    │  │TicketQA  │ │Resolution│ │RCAAnalysis│  │                     │
│    │  └──────────┘ └──────────┘ └──────────┘  │                     │
│    │  ┌──────────────────┐                    │                     │
│    │  │ExecutiveSummary  │                    │                     │
│    │  └──────────────────┘                    │                     │
│    └──────────────────────────────────────────┘                     │
│                                                                     │
│    ┌──────────────────────────────────────────┐                     │
│    │          LLM / Embedding Layer           │                     │
│    │  ┌──────────────┐  ┌──────────────────┐  │                     │
│    │  │ Ollama LLM   │  │Granite Embedding │  │                     │
│    │  │ (granite4)    │  │  (granite-30m)   │  │                     │
│    │  └──────────────┘  └──────────────────┘  │                     │
│    └──────────────────────────────────────────┘                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                     DATA LAYER                                      │
│  ┌────────────────────┐  ┌────────────────────────────────┐        │
│  │knowledge/.okf/     │  │vectordb/                       │        │
│  │  ├── glossary/     │  │  ├── index.faiss               │        │
│  │  ├── policies/     │  │  └── metadata.pkl              │        │
│  │  ├── runbooks/     │  │                                │        │
│  │  ├── services/     │  └────────────────────────────────┘        │
│  │  ├── systems/      │                                            │
│  │  └── index.md      │                                            │
│  └────────────────────┘                                            │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3. Directory Structure

```
itsm-okf-enterprise/
├── app.py                          # CLI entry point
├── agent.py                        # Central orchestrator (ITSMAgent)
├── config.py                       # All configuration constants
├── ingest.py                       # One-shot ingestion pipeline
├── requirements.txt                # Python dependencies
│
├── embeddings/
│   └── granite_embedding.py        # Ollama-based embedding client
│
├── graph/
│   └── okf_graph.py                # Knowledge graph expansion
│
├── ingestion/
│   ├── okf_loader.py               # Markdown file loader + link extractor
│   ├── document_builder.py         # Document → chunked node builder
│   └── chunker.py                  # Sliding-window text chunker
│
├── knowledge/
│   └── .okf/                       # OKF knowledge base (markdown)
│       ├── index.md
│       ├── glossary/
│       ├── policies/
│       ├── runbooks/
│       ├── services/
│       └── systems/
│
├── llm/
│   └── ollama_llm.py               # DSPy + Ollama LLM configuration
│
├── memory/
│   └── conversation_memory.py      # Sliding-window conversation history
│
├── retrieval/
│   ├── faiss_store.py              # Dense vector retrieval (FAISS)
│   ├── bm25_store.py               # Sparse keyword retrieval (BM25)
│   ├── hybrid_retriever.py         # Orchestrates dense + sparse + RRF
│   └── rrf.py                      # Reciprocal Rank Fusion
│
├── router/
│   └── skill_router.py             # Keyword-based intent classifier
│
├── skills/
│   ├── signature.py                # DSPy signature definitions
│   ├── ticket_qa.py                # Q&A skill module
│   ├── resolution_recommendation.py # Resolution recommendation skill
│   ├── rca_analysis.py             # Root Cause Analysis skill
│   └── executive_summary.py        # Executive summary skill
│
├── tests/
│   ├── test_skills.py              # End-to-end skill integration tests
│   └── test_retrieval.py           # Retrieval pipeline tests
│
├── utils/
│   └── confidence.py               # Confidence score calculator
│
└── vectordb/
    ├── index.faiss                 # Persisted FAISS index
    └── metadata.pkl                # Persisted chunk metadata
```

---

## 4. Module-by-Module Architecture

### 4.1 Entry Point — `app.py`

A simple CLI loop that:
1. Configures the LLM via `configure_llm()`
2. Instantiates the `ITSMAgent`
3. Accepts user input in a `while True` loop
4. Calls `agent.ask(question)` and prints the answer, confidence score, and source files

No web server or REST API — this is a **terminal-based interactive assistant**.

---

### 4.2 Orchestrator — `agent.py` (ITSMAgent)

The central coordinator. It holds references to every subsystem:

| Component       | Responsibility                                      |
|-----------------|-----------------------------------------------------|
| `OKFGraph`      | Knowledge graph expansion of retrieved documents    |
| `SkillRouter`   | Classifies user intent to select a skill            |
| `HybridRetriever` | Dense + sparse retrieval with RRF fusion          |
| `ConversationMemory` | Sliding-window chat history (max 10 turns)     |
| `RCAModule`     | Root cause analysis via DSPy                        |
| `TicketQAModule` | General ITSM question answering via DSPy           |
| `ResolutionModule` | Resolution recommendation via DSPy                |
| `ExecutiveSummaryModule` | Executive summary generation via DSPy         |

**Request flow:**

```
user query
    │
    ▼
SkillRouter.route(query)          →  skill label
    │
    ▼
ConversationMemory.get_context()  →  conversation history string
    │
    ▼
HybridRetriever.retrieve(query)   →  ranked documents + scores
    │
    ▼
OKFGraph.expand(docs)             →  expanded documents (linked nodes)
    │
    ▼
Sort by score, take top-K         →  final context documents
    │
    ▼
Concatenate into final_context    →  conversation history + knowledge context
    │
    ▼
Dispatch to skill module          →  skill-specific answer
    │
    ▼
ConversationMemory.add(q, answer) →  update history
    │
    ▼
Return {answer, sources, confidence}
```

**Key design decisions:**
- Graph expansion applies a **0.5x score penalty** to linked documents, so primary retrieved documents always rank higher than their graph neighbors.
- Top-K context is configurable via `TOPK_CONTEXT` (default: 5).
- Sources are deduplicated by file path and capped at `TOPK_SOURCES` (default: 3).

---

### 4.3 Configuration — `config.py`

All tunable parameters in a single file:

| Parameter             | Default          | Purpose                                      |
|-----------------------|------------------|----------------------------------------------|
| `OLLAMA_BASE_URL`    | `localhost:11434`| Ollama server endpoint                       |
| `EMBEDDING_MODEL`    | `granite-embedding:30m` | Embedding model name                |
| `LLM_MODEL`          | `granite4:latest`| Chat/completion model name                   |
| `CHUNK_SIZE`         | 1000             | Characters per text chunk                    |
| `CHUNK_OVERLAP`      | 100              | Overlap between consecutive chunks           |
| `TOP_K`              | 5                | Default retrieval top-K                      |
| `TOPK_DENSE`         | 20               | FAISS search depth                           |
| `TOPK_SPARSE`        | 20               | BM25 search depth                            |
| `TOPK_FUSED`         | 10               | Post-RRF fusion count                        |
| `TOPK_CONTEXT`       | 5                | Final context documents sent to LLM          |
| `TOPK_SOURCES`       | 3                | Source files shown to user                   |
| `GRAPH_EXPANSION_LIMIT` | 1              | Max linked nodes to expand per retrieved doc |
| `OKF_PATH`           | `knowledge/.okf`| Root path of OKF knowledge base              |
| `VECTOR_DB_PATH`     | `vectordb`       | Persisted FAISS index directory              |

---

### 4.4 Ingestion Pipeline — `ingest.py`

A standalone script that runs once to build the vector database.

```
┌─────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ OKFLoader   │───▶│ DocumentBuilder  │───▶│ GraniteEmbedding│
│ (load .md)  │    │ (chunk + meta)   │    │ (vectorize)     │
└─────────────┘    └──────────────────┘    └────────┬────────┘
                                                    │
                                            ┌───────▼────────┐
                                            │ FAISS IndexFlatIP│
                                            │ + metadata.pkl  │
                                            └────────────────┘
```

#### 4.4.1 OKFLoader (`ingestion/okf_loader.py`)

- Recursively walks `knowledge/.okf/` and loads all `.md` files
- Extracts YAML-like frontmatter (manual, not parsed)
- Uses regex `\[\[(.*?)\]\]` to extract **wiki-style links** between documents — these become the edges of the knowledge graph
- Returns a list of document dicts: `{file, title, links, text}`

#### 4.4.2 TextChunker (`ingestion/chunker.py`)

- Implements a **fixed-size sliding window chunker** with configurable overlap
- `CHUNK_SIZE = 1000` characters, `CHUNK_OVERLAP = 100` characters
- Step size = `chunk_size - overlap` = 900 characters
- No semantic or heading-aware splitting — pure character-level

#### 4.4.3 DocumentBuilder (`ingestion/document_builder.py`)

- Takes raw documents from `OKFLoader` and splits them via `TextChunker`
- Produces **node dicts** with: `id`, `file`, `title`, `category` (parent folder name), `chunk`, `chunk_num`, `links`
- The `links` field carries forward the wiki-links from the source document for graph expansion

#### 4.4.4 Embedding + Indexing (`ingest.py` main)

- Calls `GraniteEmbedding.batch_embed()` on all chunk texts
- Converts to NumPy float32 array, applies **L2 normalization**
- Builds a `FAISS.IndexFlatIP` (Inner Product index — equivalent to cosine similarity on normalized vectors)
- Persists: `index.faiss` (FAISS index) + `metadata.pkl` (node list, pickled)

---

### 4.5 Embedding Layer — `embeddings/granite_embedding.py`

- Wraps the **Ollama REST API** at `POST /api/embeddings`
- Model: `granite-embedding:30m` (IBM Granite 30M parameter embedding model)
- `embed(text)` → single vector; `batch_embed(texts)` → list of vectors (sequential, not batched at API level)
- Returns raw float lists from Ollama

---

### 4.6 LLM Layer — `llm/ollama_llm.py`

- Uses **DSPy's `LM` class** configured for Ollama's chat endpoint
- Model: `granite4:latest` (IBM Granite 4)
- `api_base` points to local Ollama server
- `cache=False` — no DSPy prompt caching
- `configure_llm()` sets the global DSPy LM configuration via `dspy.configure(lm=lm)`

---

### 4.7 Retrieval Layer

#### 4.7.1 HybridRetriever (`retrieval/hybrid_retriever.py`)

Orchestrates three retrieval strategies:

```
              query
               │
       ┌───────┴───────┐
       │               │
  ┌────▼────┐    ┌─────▼─────┐
  │  FAISS  │    │   BM25    │
  │ (dense) │    │  (sparse) │
  └────┬────┘    └─────┬─────┘
       │               │
       └───────┬───────┘
               │
        ┌──────▼──────┐
        │  RRF Fusion │
        │  (k=60)     │
        └──────┬──────┘
               │
        Deduplicate + Top-K
               │
        Ranked Results
```

Both dense and sparse retrievers search with `top_k=10` by default, then RRF merges and deduplicates to produce the final `TOPK_FUSED` (10) results.

#### 4.7.2 FAISSRetriever (`retrieval/faiss_store.py`)

- Loads the persisted FAISS index and metadata pickle at init
- On `search(query)`:
  1. Embeds the query via `GraniteEmbedding.embed()`
  2. L2-normalizes the query vector
  3. Performs inner-product search on the FAISS index
  4. Returns `[{id, score, node}, ...]` sorted by score descending

#### 4.7.3 BM25Retriever (`retrieval/bm25_store.py`)

- Loads metadata pickle at init
- Tokenizes corpus via simple `.lower().split()` (whitespace tokenization)
- Builds a `BM25Okapi` index from the tokenized corpus
- On `search(query)`:
  1. Tokenizes query the same way
  2. Computes BM25 scores against all documents
  3. Returns top-K results sorted by score

#### 4.7.4 Reciprocal Rank Fusion — RRF (`retrieval/rrf.py`)

- Implements the standard RRF formula: `score = Σ 1/(k + rank)` where `k=60`
- Takes multiple ranked lists (dense + sparse), merges by document ID
- Returns a single sorted list of `(doc_id, fused_score)` tuples
- Benefits: combines semantic understanding (dense) with exact keyword matching (sparse)

---

### 4.8 Knowledge Graph — `graph/okf_graph.py`

A lightweight, document-link-based knowledge graph:

- Built from the `links` field in each node (extracted from `[[wiki_links]]` in markdown)
- On `expand(retrieved_nodes, max_links=1)`:
  1. Builds a title→node lookup map (strips `.md` extension from titles)
  2. For each retrieved node, follows up to `max_links` linked documents
  3. Linked documents are appended with a **0.5x score multiplier** (penalty for being a graph neighbor rather than a direct retrieval)
- Purpose: **contextual enrichment** — if a runbook references a system, the system's documentation is also pulled in
- `GRAPH_EXPANSION_LIMIT = 1` means only the first link per document is followed

---

### 4.9 Skill Router — `router/skill_router.py`

A **keyword-based intent classifier** (no LLM needed):

| Keywords                              | Skill       |
|---------------------------------------|-------------|
| `root cause`, `rca`, `why did`        | `rca`       |
| `recommend`, `fix`, `resolve`, `solution` | `resolution` |
| `summary`, `summarize`, `executive`   | `summary`   |
| (anything else)                       | `qa`        |

Returns a string label: `"qa"`, `"rca"`, `"resolution"`, or `"summary"`.

---

### 4.10 Skills Layer

All skills are built on **DSPy** — a framework for structured LLM programming.

#### 4.10.1 Signatures (`skills/signature.py`)

Four DSPy `Signature` classes define input/output contracts:

| Signature                 | Inputs               | Output             | Purpose                    |
|---------------------------|----------------------|--------------------|----------------------------|
| `TicketQA`               | `context`, `question` | `answer`           | General Q&A                |
| `ResolutionRecommendation` | `context`, `incident` | `recommendation` | Fix/resolution steps       |
| `RCAAnalysis`            | `context`, `incident` | `root_cause`       | Root cause identification  |
| `ExecutiveSummary`       | `context`, `content`  | `summary`          | Executive-level summary    |

#### 4.10.2 Skill Modules

Each module is a `dspy.Module` that wraps a `dspy.Predict` call:

- **TicketQAModule** — answers general ITSM questions using retrieved context
- **ResolutionModule** — recommends resolution steps for a described incident
- **RCAModule** — analyzes an incident description to identify likely root cause
- **ExecutiveSummaryModule** — generates an executive-level summary of content

All modules receive the **combined context** (conversation history + retrieved knowledge) and produce a structured output.

---

### 4.11 Conversation Memory — `memory/conversation_memory.py`

- Simple in-memory list of `{question, answer}` dicts
- **Sliding window** of the last 10 exchanges (FIFO eviction)
- `get_context()` formats history as `"Q: ...\nA: ..."` pairs joined by newlines
- Injected into the LLM context alongside retrieved knowledge
- **Session-only** — no persistence across restarts

---

### 4.12 Confidence Scoring — `utils/confidence.py`

- Takes the list of retrieved documents with scores
- Returns `min(max_score × 100, 100)` rounded to 2 decimal places
- The max score comes from the highest-ranked document after RRF fusion and graph expansion
- Provides a simple proxy for retrieval quality — higher score means the system found a closely matching document
- Capped at 100% to avoid overflow

---

## 5. Knowledge Base — OKF Structure

The OKF (Operational Knowledge Framework) is a structured markdown knowledge base at `knowledge/.okf/`:

```
.okf/
├── index.md                    # Master index with wiki-links to all docs
├── glossary/                   # ITSM terminology definitions
│   ├── incident.md
│   ├── problem.md
│   └── change.md
├── policies/                   # Organizational policies
│   ├── sla.md                  # Service Level Agreements (P1-P4)
│   ├── incident_priority.md    # Priority classification
│   └── escalation_matrix.md    # Escalation procedures
├── runbooks/                   # Step-by-step operational procedures
│   ├── password_reset.md
│   ├── vpn_troubleshooting.md
│   ├── laptop_rebuild.md
│   ├── email_issue.md
│   └── printer_issue.md
├── services/                   # IT service descriptions
│   ├── vpn_service.md
│   ├── email_service.md
│   └── network_service.md
└── systems/                    # System/platform documentation
    ├── servicenow.md
    ├── active_directory.md
    ├── sap.md
    ├── jira.md
    └── outlook.md
```

**Key design patterns:**
- **Wiki-links** (`[[document_name]]`) create explicit cross-references between documents — these become the knowledge graph edges
- **Category folders** become the `category` field in chunk metadata (used for filtering, though not currently leveraged in retrieval)
- **Frontmatter** provides metadata (type, title, owner) — currently raw text, not parsed
- Each document is self-contained but linked, enabling graph traversal for contextual enrichment

---

## 6. Data Flow

### 6.1 Ingestion (offline, run once)

```
knowledge/.okf/**/*.md
        │
        ▼
   OKFLoader.load_documents()
        │  extracts text, title, links
        ▼
   DocumentBuilder.build()
        │  chunks text (1000 chars, 100 overlap)
        │  produces node dicts
        ▼
   GraniteEmbedding.batch_embed()
        │  calls Ollama /api/embeddings
        │  granite-embedding:30m model
        ▼
   FAISS IndexFlatIP (L2-normalized)
        │  cosine similarity via inner product
        ▼
   vectordb/index.faiss + metadata.pkl
```

### 6.2 Query (online, per request)

```
User question
        │
        ▼
   SkillRouter.route()
        │  keyword matching → skill label
        ▼
   ConversationMemory.get_context()
        │  last 10 Q&A pairs
        ▼
   HybridRetriever.retrieve(query)
        │  ├── FAISSRetriever.search()   → dense results
        │  ├── BM25Retriever.search()    → sparse results
        │  └── RRF.fuse()               → merged ranking
        ▼
   OKFGraph.expand(docs)
        │  follows [[wiki_links]]
        │  applies 0.5x score penalty
        ▼
   Sort by score, take top-5
        │
        ▼
   Build final_context = history + knowledge
        │
        ▼
   Dispatch to skill module
        │  ├── qa → TicketQAModule
        │  ├── resolution → ResolutionModule
        │  ├── rca → RCAModule
        │  └── summary → ExecutiveSummaryModule
        ▼
   DSPy.Predict(signature, context, input)
        │  LLM inference via Ollama (granite4)
        ▼
   Store in memory, compute confidence
        │
        ▼
   Return {answer, sources, confidence}
```

---

## 7. Technology Stack

| Layer              | Technology                          | Purpose                                    |
|--------------------|-------------------------------------|--------------------------------------------|
| **LLM Framework**  | DSPy                                | Declarative prompt programming             |
| **LLM Runtime**    | Ollama (local)                      | Self-hosted inference                      |
| **Chat Model**     | IBM Granite 4 (`granite4:latest`)   | Text generation                            |
| **Embedding Model**| IBM Granite 30M (`granite-embedding:30m`) | Dense vector embeddings             |
| **Vector Store**   | FAISS (`IndexFlatIP`)               | Dense similarity search (cosine via IP)    |
| **Sparse Retrieval**| BM25Okapi (`rank-bm25`)           | Keyword-based retrieval                    |
| **Fusion**         | Reciprocal Rank Fusion (RRF)        | Combines dense + sparse rankings           |
| **Knowledge Graph**| Custom (wiki-link based)            | Document cross-reference expansion         |
| **Data Format**    | Markdown with `[[wiki_links]]`     | Knowledge base documents                   |
| **Persistence**    | FAISS binary + Python pickle        | Vector index + metadata storage            |
| **Python Version** | 3.14 (per venv)                     | Runtime                                    |

---

## 8. Design Patterns and Architectural Decisions

### 8.1 Hybrid Retrieval with RRF
- **Why**: Dense retrieval excels at semantic similarity but misses exact keyword matches; BM25 excels at keyword matching but misses semantic similarity. RRF combines both without requiring score normalization.
- **Trade-off**: Two separate indexes must be maintained and searched, but the fusion significantly improves recall.

### 8.2 Knowledge Graph via Wiki-Links
- **Why**: Pure retrieval returns isolated chunks. Graph expansion adds related documents that were explicitly linked by human authors, providing richer context.
- **Trade-off**: The graph is shallow (only `max_links=1` expansion) and uses a simple 0.5x score penalty rather than learned edge weights. This is lightweight but may miss important relationships.

### 8.3 Skill-Based Routing
- **Why**: Different ITSM tasks require different LLM behaviors (diagnosis vs. recommendation vs. summary). Keyword routing is simple, fast, and deterministic.
- **Trade-off**: No LLM call for classification (zero latency/cost), but limited to predefined keyword patterns. Cannot handle ambiguous or multi-intent queries.

### 8.4 Local-First Architecture
- **Why**: ITSM data is sensitive. Running everything locally (Ollama) means no data leaves the network.
- **Trade-off**: Requires local Ollama setup and model downloads. No cloud scaling or GPU clusters.

### 8.5 DSPy for Prompt Management
- **Why**: DSPy separates prompt logic (signatures) from execution (predict), making prompts testable and optimizable.
- **Trade-off**: Adds a dependency and learning curve, but provides structured output parsing and future optimization hooks.

### 8.6 Sliding Window Memory
- **Why**: Maintains conversation context for multi-turn interactions without growing unbounded.
- **Trade-off**: Limited to 10 turns. No persistence across sessions. No summarization of older history.

---

## 9. Key Metrics and Tuning Parameters

| Metric                  | Current Value | Impact                                                |
|-------------------------|---------------|-------------------------------------------------------|
| Chunk size              | 1000 chars    | Larger = more context per chunk, fewer total chunks    |
| Chunk overlap           | 100 chars     | Prevents context loss at chunk boundaries              |
| Dense retrieval depth   | 20            | How many candidates FAISS returns before fusion        |
| Sparse retrieval depth  | 20            | How many candidates BM25 returns before fusion         |
| RRF k parameter         | 60            | Standard value; controls rank score decay              |
| Post-fusion count       | 10            | Candidates after RRF before graph expansion            |
| Graph expansion limit   | 1 link/doc    | Controls how many linked docs are followed             |
| Final context count     | 5 docs        | Sent to LLM — balance between context and token budget |
| Source display limit    | 3 files       | Shown to user for attribution                          |
| Memory window           | 10 turns      | Conversation history depth                             |
| Confidence calculation  | max_score × 100 | Simple metric; capped at 100%                        |

---

## 10. Strengths

1. **Fully local** — no cloud dependencies, suitable for air-gapped or regulated environments
2. **Hybrid retrieval** — combines semantic + keyword search for robust recall
3. **Knowledge graph enrichment** — wiki-links provide human-curated document relationships
4. **Modular skills** — easy to add new ITSM skills by adding a DSPy signature + module
5. **Simple deployment** — single Python process, no Docker or orchestration needed
6. **Configurable** — all parameters centralized in `config.py`
7. **Deterministic routing** — keyword-based routing is fast and predictable

---

## 11. Limitations and Future Improvements

| Area                     | Current State                    | Potential Improvement                                    |
|--------------------------|----------------------------------|----------------------------------------------------------|
| **Embedding batch API**  | Sequential per-document calls    | Use Ollama's batch endpoint or async calls                |
| **Chunking**             | Fixed character window           | Semantic chunking (heading-aware, sentence-boundary)     |
| **Graph weights**        | Static 0.5x penalty              | Learned edge weights or PageRank-style importance         |
| **Skill routing**        | Keyword matching only            | LLM-based classification or intent detection             |
| **Memory persistence**   | In-memory only                   | SQLite or file-based session persistence                 |
| **Frontmatter parsing**  | Raw text, not extracted          | YAML parser for metadata (type, owner, priority)         |
| **Confidence scoring**   | Max score only                   | Ensemble scoring (avg, weighted, calibrated)             |
| **FAISS index type**     | FlatIP (brute force)             | IVF or HNSW for larger knowledge bases                   |
| **Test coverage**        | Manual integration tests         | Unit tests, pytest fixtures, mock embeddings             |
| **Error handling**       | Minimal (raise on failure)       | Graceful fallbacks, retry logic, logging                 |
| **API layer**            | CLI only                         | REST/GraphQL API for integration with ticketing systems  |
| **Streaming output**     | Full response at once            | Stream LLM tokens for real-time feedback                 |

---

## 12. Running the System

### Prerequisites
1. Install and run **Ollama** locally (`ollama serve`)
2. Pull required models:
   ```bash
   ollama pull granite4:latest
   ollama pull granite-embedding:30m
   ```
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Ingestion (first time or after knowledge base changes)
```bash
python ingest.py
```

### Interactive Session
```bash
python app.py
```

### Tests
```bash
python -m tests.test_retrieval
python tests/test_skills.py
```

---

*Document generated for `itsm-okf-enterprise` — Architecture v1.0*
