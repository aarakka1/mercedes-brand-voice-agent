import time

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from opentelemetry.trace import StatusCode

from src.config import GROQ_API_KEY, GROQ_MODEL
from src.graph.state import AgentState
from src.telemetry.setup import get_meter, get_tracer
from src.tools.faiss_store import query_store

_PROMPT = ChatPromptTemplate.from_template(
    """You are an elite Mercedes-Benz copywriter. Your work has appeared in Vogue, The Financial Times,
and flagship dealership launches worldwide. You write with surgical precision and emotional intelligence.

---

## Brand Voice Guide
{brand_rules}

## Reference Material (from brand archive)
{reference_material}

---

## Client Brief
{brief}

---

Write original Mercedes-Benz marketing copy that brings this brief to life.

Format your response exactly as:

**HEADLINE:**
[Your headline here]

**BODY COPY:**
[2–4 paragraphs of polished copy]

**CTA:**
[Your call to action]

**TAGLINE:**
[A Mercedes-appropriate closing line]"""
)


def copywriter_node(state: AgentState) -> dict:
    tracer = get_tracer()
    meter = get_meter()

    duration_histogram = meter.create_histogram(
        "copywriter.duration_ms",
        description="Copywriter agent execution time in milliseconds",
    )
    pipeline_counter = meter.create_counter(
        "pipeline.runs_completed",
        description="Number of successfully completed pipeline runs",
    )

    with tracer.start_as_current_span("agent.copywriter") as span:
        start = time.time()

        try:
            llm = ChatGroq(model=GROQ_MODEL, api_key=GROQ_API_KEY, temperature=0.72)
            brief = state.get("brief", "")
            brand_rules = state.get("brand_rules", "")

            reference_docs = query_store(brief, k=4)
            reference_material = (
                "\n\n".join(reference_docs)
                if reference_docs
                else "No additional reference material available."
            )

            span.set_attribute("copywriter.brief_chars", len(brief))
            span.set_attribute("copywriter.brand_rules_chars", len(brand_rules))
            span.set_attribute("copywriter.rag_chunks_retrieved", len(reference_docs))

            response = (_PROMPT | llm).invoke(
                {
                    "brand_rules": brand_rules,
                    "reference_material": reference_material,
                    "brief": brief,
                }
            )
            generated_copy = response.content

            span.set_attribute("copywriter.output_chars", len(generated_copy))
            span.set_status(StatusCode.OK)

            elapsed_ms = (time.time() - start) * 1000
            duration_histogram.record(elapsed_ms)
            pipeline_counter.add(1)

        except Exception as e:
            span.set_status(StatusCode.ERROR, str(e))
            raise

    return {
        "generated_copy": generated_copy,
        "status": "Copy generation complete",
    }
