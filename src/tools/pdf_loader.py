from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader


def load_pdfs(pdf_dir: str) -> list[str]:
    """Load and chunk all PDFs from the given directory."""
    pdf_path = Path(pdf_dir)
    if not pdf_path.exists():
        return []

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts: list[str] = []

    for pdf_file in pdf_path.glob("*.pdf"):
        try:
            loader = PyPDFLoader(str(pdf_file))
            docs = loader.load()
            chunks = splitter.split_documents(docs)
            texts.extend(chunk.page_content for chunk in chunks if chunk.page_content.strip())
        except Exception as e:
            print(f"[pdf_loader] Skipping {pdf_file.name}: {e}")

    return texts
