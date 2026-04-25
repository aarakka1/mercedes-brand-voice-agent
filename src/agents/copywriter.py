from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.config import GROQ_API_KEY, GROQ_MODEL
from src.graph.state import AgentState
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

Your copy must:
- Open with a headline that is spare, powerful, and surprising
- Carry the brand's confident, sophisticated voice throughout
- Use specific, concrete language — never vague or generic
- Incorporate brand vocabulary naturally (never force it)
- End with a CTA that invites rather than demands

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
    llm = ChatGroq(model=GROQ_MODEL, api_key=GROQ_API_KEY, temperature=0.72)

    brief = state.get("brief", "")
    brand_rules = state.get("brand_rules", "")

    # Retrieve the most relevant brand reference chunks for this specific brief
    reference_docs = query_store(brief, k=4)
    reference_material = (
        "\n\n".join(reference_docs)
        if reference_docs
        else "No additional reference material available."
    )

    response = ((_PROMPT) | llm).invoke(
        {
            "brand_rules": brand_rules,
            "reference_material": reference_material,
            "brief": brief,
        }
    )

    return {
        "generated_copy": response.content,
        "status": "Copy generation complete",
    }
