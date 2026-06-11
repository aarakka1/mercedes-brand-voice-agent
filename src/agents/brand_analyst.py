import time

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from opentelemetry.trace import StatusCode

from src.config import GROQ_API_KEY, GROQ_MODEL
from src.graph.state import AgentState
from src.telemetry.setup import get_meter, get_tracer
from src.tools.faiss_store import build_faiss_store

_PROMPT = ChatPromptTemplate.from_template(
    """You are a senior brand strategist specializing in luxury automotive identity.

Analyze the Mercedes-Benz marketing materials below and produce a detailed, actionable Brand Voice Guide.

## Source Materials
{content}

---

Structure your Brand Voice Guide using exactly these sections:

### 1. Tone
### 2. Voice Personality
### 3. Language Style
### 4. Power Vocabulary
### 5. Brand Themes & Pillars
### 6. Headline Patterns
### 7. Do's
### 8. Don'ts
### 9. CTA Philosophy

Be specific and reference the source material where possible."""
)


def brand_analyst_node(state: AgentState) -> dict:
    tracer = get_tracer()
    meter = get_meter()

    duration_histogram = meter.create_histogram(
        "brand_analyst.duration_ms",
        description="Brand Analyst agent execution time in milliseconds",
    )

    with tracer.start_as_current_span("agent.brand_analyst") as span:
        start = time.time()

        try:
            llm = ChatGroq(model=GROQ_MODEL, api_key=GROQ_API_KEY, temperature=0.1)
            docs = state.get("research_docs", [])

            span.set_attribute("brand_analyst.input_docs", len(docs))

            # Build FAISS index
            if docs:
                build_faiss_store(docs)

            combined = "\n\n---\n\n".join(docs)
            if len(combined) > 14000:
                combined = combined[:14000] + "\n\n[...truncated...]"

            span.set_attribute("brand_analyst.content_chars", len(combined))

            response = (_PROMPT | llm).invoke({"content": combined})
            brand_rules = response.content

            span.set_attribute("brand_analyst.output_chars", len(brand_rules))
            span.set_status(StatusCode.OK)

            elapsed_ms = (time.time() - start) * 1000
            duration_histogram.record(elapsed_ms)

        except Exception as e:
            span.set_status(StatusCode.ERROR, str(e))
            raise

    return {
        "brand_rules": brand_rules,
        "status": "Brand voice analysis complete",
    }
