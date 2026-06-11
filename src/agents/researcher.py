import time

from opentelemetry.trace import StatusCode

from src.config import PDF_DIR, TAVILY_API_KEY, TAVILY_QUERIES
from src.graph.state import AgentState
from src.telemetry.setup import get_meter, get_tracer
from src.tools.faiss_store import load_faiss_store
from src.tools.pdf_loader import load_pdfs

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
    like "best" or "greatest" — instead, show through specificity.""",

    """Mercedes-Benz Tagline Philosophy: Taglines are spare and resonant. "The Best or Nothing"
    encapsulates the brand's non-negotiable commitment to quality. Headlines follow a
    subject-verb-impact structure. Emotional payoff comes at the end.""",

    """Mercedes-Benz EV Positioning (EQ line): The EQ sub-brand marries electric innovation
    with Mercedes heritage. Key themes: silent power, intelligent efficiency, sensory experience.
    Avoid tech-startup hyperbole — this is luxury technology, not disruption for its own sake.""",
]


def researcher_node(state: AgentState) -> dict:
    tracer = get_tracer()
    meter = get_meter()

    doc_counter = meter.create_counter(
        "researcher.docs_collected",
        description="Total documents collected by the Researcher agent",
    )
    duration_histogram = meter.create_histogram(
        "researcher.duration_ms",
        description="Researcher agent execution time in milliseconds",
    )

    with tracer.start_as_current_span("agent.researcher") as span:
        start = time.time()
        docs: list[str] = []

        try:
            # 1. Load PDFs
            pdf_texts = load_pdfs(PDF_DIR)
            if pdf_texts:
                docs.extend(pdf_texts)
            span.set_attribute("researcher.pdf_chunks", len(pdf_texts))

            # 2. Load pre-built FAISS index if available
            load_faiss_store()

            # 3. Tavily web search
            web_count = 0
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
                                web_count += 1
                except Exception as e:
                    span.set_attribute("researcher.tavily_error", str(e))

            span.set_attribute("researcher.web_snippets", web_count)

            # 4. Fallback seed
            if not docs:
                docs.extend(_SEED_CONTENT)
                span.set_attribute("researcher.used_seed", True)

            span.set_attribute("researcher.total_docs", len(docs))
            span.set_status(StatusCode.OK)

            elapsed_ms = (time.time() - start) * 1000
            doc_counter.add(len(docs))
            duration_histogram.record(elapsed_ms)

        except Exception as e:
            span.set_status(StatusCode.ERROR, str(e))
            raise

    return {
        "research_docs": docs,
        "status": f"Research complete: {len(docs)} documents collected",
    }
