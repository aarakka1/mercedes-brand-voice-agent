import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")

GROQ_MODEL = "llama-3.3-70b-versatile"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

PDF_DIR = "data/pdfs"
FAISS_INDEX_PATH = "data/faiss_index"

TAVILY_QUERIES = [
    "Mercedes-Benz brand voice marketing strategy luxury",
    "Mercedes-Benz advertising copywriting style tone",
    "Mercedes-Benz brand identity positioning pillars",
]
