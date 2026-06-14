import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
VECTOR_STORE_DIR = os.path.join(BASE_DIR, "vector_store")
LOG_DIR = os.path.join(BASE_DIR, "logs")
MODELS_DIR = os.path.join(BASE_DIR, "models")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

EMBED_MODEL = "all-MiniLM-L6-v2"

LLM_MODEL_PATH = os.path.join(
    MODELS_DIR,
    "tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"
)

TOP_K = 5

for d in [DATA_DIR, VECTOR_STORE_DIR, LOG_DIR, MODELS_DIR]:
    os.makedirs(d, exist_ok=True)