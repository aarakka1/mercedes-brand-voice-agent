import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")

# Grafana Cloud OTLP (optional — observability)
GRAFANA_OTLP_ENDPOINT: str = os.getenv("GRAFANA_OTLP_ENDPOINT", "")  # e.g. https://otlp-gateway-prod-us-east-0.grafana.net/otlp
GRAFANA_INSTANCE_ID: str = os.getenv("GRAFANA_INSTANCE_ID", "")       # numeric instance ID
GRAFANA_API_KEY: str = os.getenv("GRAFANA_API_KEY", "")

GROQ_MODEL = "llama-3.1-8b-instant"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

PDF_DIR = "data/pdfs"
FAISS_INDEX_PATH = "data/faiss_index"

TAVILY_QUERIES = [
    "Mercedes-Benz brand voice marketing strategy luxury",
    "Mercedes-Benz advertising copywriting style tone",
    "Mercedes-Benz brand identity positioning pillars",
]
