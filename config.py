import os

# ==========================================
# OLLAMA
# ==========================================

OLLAMA_BASE_URL = "http://localhost:11434"

EMBEDDING_MODEL = "granite-embedding:30m"

LLM_MODEL = "granite4:latest"

# ==========================================
# CHUNKING
# ==========================================

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 100

# ==========================================
# RETRIEVAL
# ==========================================

TOP_K = 5

# ==========================================
# PATHS
# ==========================================

OKF_PATH = "knowledge/.okf"

VECTOR_DB_PATH = "vectordb"

FAISS_INDEX_FILE = os.path.join(
    VECTOR_DB_PATH,
    "index.faiss"
)

METADATA_FILE = os.path.join(
    VECTOR_DB_PATH,
    "metadata.pkl"
)


TOPK_DENSE = 20
TOPK_SPARSE = 20
TOPK_FUSED = 10
TOPK_CONTEXT = 5
TOPK_SOURCES = 3
GRAPH_EXPANSION_LIMIT = 1