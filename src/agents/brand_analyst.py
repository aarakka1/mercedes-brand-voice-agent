from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.config import GROQ_API_KEY, GROQ_MODEL
from src.graph.state import AgentState
from src.tools.faiss_store import build_faiss_store

_PROMPT = ChatPromptTemplate.from_template(
    """You are a senior brand strategist specializing in luxury automotive identity.

Analyze the Mercedes-Benz marketing materials below and produce a detailed, actionable Brand Voice Guide.

## Source Materials
{content}

---

Structure your Brand Voice Guide using exactly these sections:

### 1. Tone
The emotional register of the brand's communication (e.g., confident, sophisticated, measured).

### 2. Voice Personality
The brand's character traits as if it were a person.

### 3. Language Style
- Sentence structure preferences
- Formality level
- Grammar and punctuation conventions

### 4. Power Vocabulary
A curated list of high-frequency brand words and phrases that embody Mercedes-Benz.

### 5. Brand Themes & Pillars
Core ideas that must permeate every piece of copy.

### 6. Headline Patterns
How Mercedes structures headlines — with examples.

### 7. Do's
Writing behaviors to emulate.

### 8. Don'ts
Patterns that break brand voice.

### 9. CTA Philosophy
How Mercedes-Benz invites action without pressure.

Be specific and reference the source material where possible."""
)


def brand_analyst_node(state: AgentState) -> dict:
    llm = ChatGroq(model=GROQ_MODEL, api_key=GROQ_API_KEY, temperature=0.1)

    docs = state.get("research_docs", [])

    # Build FAISS index from all research docs
    if docs:
        build_faiss_store(docs)

    # Truncate to fit context window (~12k chars of source material is plenty)
    combined = "\n\n---\n\n".join(docs)
    if len(combined) > 14000:
        combined = combined[:14000] + "\n\n[...content truncated...]"

    response = ((_PROMPT) | llm).invoke({"content": combined})

    return {
        "brand_rules": response.content,
        "status": "Brand voice analysis complete",
    }
