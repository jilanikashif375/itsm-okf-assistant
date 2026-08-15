# ITSM OKF Assistant

A local-first Retrieval-Augmented Generation (RAG) system for IT Service Management. Ingests an internal Operational Knowledge Framework (OKF) — structured markdown documents — and answers queries using hybrid vector+keyword search, knowledge graph expansion, and specialized LLM skill modules.

All inference runs locally via **Ollama** with IBM Granite models. No cloud API keys required.

## Features

- **Hybrid Retrieval** — Combines FAISS dense vectors with BM25 keyword search via Reciprocal Rank Fusion
- **Knowledge Graph** — Expands results through wiki-link document relationships
- **Skill Routing** — Dispatches queries to specialized modules: Q&A, root-cause analysis, resolution recommendation, executive summary
- **Local Inference** — Runs entirely on-device via Ollama (Granite 4 + Granite Embedding 30M)
- **Conversation Memory** — Sliding-window chat history for multi-turn context
- **Confidence Scoring** — Returns a confidence metric based on retrieval quality

## Architecture

```
User Query
    │
    ▼
SkillRouter (keyword intent classification)
    │
    ▼
HybridRetriever
  ├─ FAISSRetriever (dense)
  ├─ BM25Retriever (sparse)
  └─ RRF Fusion
    │
    ▼
OKFGraph (wiki-link expansion)
    │
    ▼
DSPy Skill Module (Q&A / RCA / Resolution / Summary)
    │
    ▼
Answer + Confidence + Sources
```

## Prerequisites

1. [Ollama](https://ollama.com) installed and running
2. Pull required models:
   ```bash
   ollama pull granite4:latest
   ollama pull granite-embedding:30m
   ```
3. Python 3.14+

## Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/itsm-okf-assistant.git
cd itsm-okf-assistant

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Ingest Knowledge Base

Build the vector index from markdown documents in `knowledge/.okf/`:

```bash
python ingest.py
```

### Start Interactive Session

```bash
python app.py
```

Type your ITSM questions and press Enter. Type `exit` to quit.

### Example Queries

- What is the VPN troubleshooting procedure?
- Why did the email service outage occur?
- Recommend a fix for the printer issue
- Summarize the SLA policy

## Project Structure

```
itsm-okf-assistant/
├── app.py                  # CLI entry point
├── agent.py                # Central orchestrator (ITSMAgent)
├── config.py               # Configuration constants
├── ingest.py               # Ingestion pipeline
├── requirements.txt
├── embeddings/             # Ollama embedding client
├── graph/                  # Knowledge graph expansion
├── ingestion/              # Document loading and chunking
├── knowledge/.okf/         # OKF knowledge base (markdown)
│   ├── glossary/
│   ├── policies/
│   ├── runbooks/
│   ├── services/
│   └── systems/
├── llm/                    # DSPy + Ollama LLM config
├── memory/                 # Conversation history
├── retrieval/              # FAISS, BM25, RRF fusion
├── router/                 # Intent classification
├── skills/                 # DSPy skill modules
├── tests/                  # Integration tests
├── utils/                  # Confidence scoring
└── vectordb/               # Persisted FAISS index
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| LLM Framework | DSPy |
| LLM Runtime | Ollama (local) |
| Chat Model | IBM Granite 4 |
| Embedding Model | IBM Granite 30M |
| Vector Store | FAISS (IndexFlatIP) |
| Sparse Retrieval | BM25Okapi |
| Fusion | Reciprocal Rank Fusion |

## Configuration

All tunable parameters are in `config.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `CHUNK_SIZE` | 1000 | Characters per text chunk |
| `CHUNK_OVERLAP` | 100 | Overlap between chunks |
| `TOPK_DENSE` | 20 | FAISS search depth |
| `TOPK_SPARSE` | 20 | BM25 search depth |
| `TOPK_FUSED` | 10 | Post-fusion count |
| `TOPK_CONTEXT` | 5 | Documents sent to LLM |
| `GRAPH_EXPANSION_LIMIT` | 1 | Max linked nodes followed |

## License

MIT
