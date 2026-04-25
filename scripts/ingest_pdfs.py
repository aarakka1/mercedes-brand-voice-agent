"""
Pre-build the FAISS index from your Mercedes-Benz PDF materials.

Run once after dropping PDFs into data/pdfs/:
    python scripts/ingest_pdfs.py

The saved index is loaded automatically by the Researcher agent on subsequent runs,
avoiding re-embedding on every pipeline invocation.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import FAISS_INDEX_PATH, PDF_DIR
from src.tools.faiss_store import build_faiss_store, save_faiss_store
from src.tools.pdf_loader import load_pdfs


def main() -> None:
    print(f"Loading PDFs from '{PDF_DIR}' ...")
    texts = load_pdfs(PDF_DIR)

    if not texts:
        print(
            "No PDFs found. Add Mercedes-Benz marketing PDFs to data/pdfs/ and re-run.\n"
            "Suggested sources:\n"
            "  • Mercedes-Benz annual reports (ir.mercedes-benz.com)\n"
            "  • Brand identity / press kit PDFs\n"
            "  • Sustainability reports (for brand values language)\n"
        )
        return

    print(f"Loaded {len(texts)} text chunks. Building FAISS index ...")
    build_faiss_store(texts)
    save_faiss_store(FAISS_INDEX_PATH)
    print(f"FAISS index saved to '{FAISS_INDEX_PATH}'. Ready to use.")


if __name__ == "__main__":
    main()
