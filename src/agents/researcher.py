from src.config import PDF_DIR, TAVILY_API_KEY, TAVILY_QUERIES
from src.graph.state import AgentState
from src.tools.faiss_store import load_faiss_store
from src.tools.pdf_loader import load_pdfs

# Fallback seed content when no PDFs or Tavily key are available
_SEED_CONTENT = [
    """Mercedes-Benz Brand Voice: The brand communicates with quiet confidence and authoritative
    precision. Every word is chosen deliberately. The tone is sophisticated without being cold,
    aspirational without being boastful. Mercedes speaks as a trusted guide into a world of
    refined excellence — never shouting, always compelling.""",

    """Mercedes-Benz Core Brand Pillars: (1) Fascination — the emotional pull of engineering
    mastery; (2) Responsibility — commitment to safety, sustainability, and society;
    (3) Perfection — uncompromising quality in every detail. These pillars inform all
    creative output: headline strategy, body copy rhythm, and visual language.""",

    """Mercedes-Benz Language Style: Use short, declarative sentences for headlines.
    Body copy is measured — never rushed. Vocabulary leans toward precision over flourish:
    "engineered," "crafted," "refined," "uncompromising," "mastery." Avoid superlatives
    like "best" or "greatest" — instead, show through specificity. Numbers and facts
    carry authority. Rhetorical questions invite reflection, not urgency.""",

    """Mercedes-Benz Tagline Philosophy: Taglines are spare and resonant. "The Best or Nothing"
    encapsulates the brand's non-negotiable commitment to quality. Headlines follow a
    subject-verb-impact structure. Emotional payoff comes at the end. White space is
    considered part of the message — restraint is strength.""",

    """Mercedes-Benz EV Positioning (EQ line): The EQ sub-brand marries electric innovation
    with Mercedes heritage. Copy emphasis: progressive yet grounded, future-forward without
    abandoning craft. Key themes: silent power, intelligent efficiency, sensory experience.
    Avoid tech-startup hyperbole — this is luxury technology, not disruption for its own sake.""",
]


def researcher_node(state: AgentState) -> dict:
    docs: list[str] = []

    # 1. Load PDFs
    pdf_texts = load_pdfs(PDF_DIR)
    if pdf_texts:
        docs.extend(pdf_texts)
        print(f"[researcher] Loaded {len(pdf_texts)} chunks from PDFs.")

    # 2. Load pre-built FAISS index if available (from ingest_pdfs.py)
    load_faiss_store()

    # 3. Tavily web search
    if TAVILY_API_KEY:
        try:
            from tavily import TavilyClient

            client = TavilyClient(api_key=TAVILY_API_KEY)
            for query in TAVILY_QUERIES:
                results = client.search(query, max_results=3)
                for r in results.get("results", []):
                    content = r.get("content", "").strip()
                    if content:
                        docs.append(content)
            print(f"[researcher] Tavily retrieved {len(docs) - len(pdf_texts)} web snippets.")
        except Exception as e:
            print(f"[researcher] Tavily error: {e}")

    # 4. Fallback seed so the pipeline always has something to work with
    if not docs:
        print("[researcher] No PDFs or Tavily results — using seed content.")
        docs.extend(_SEED_CONTENT)

    return {
        "research_docs": docs,
        "status": f"Research complete: {len(docs)} documents collected",
    }
