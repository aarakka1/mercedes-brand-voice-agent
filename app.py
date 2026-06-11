import streamlit as st

st.set_page_config(
    page_title="Mercedes-Benz Brand Voice Agent",
    page_icon="⭐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;600&family=Inter:wght@300;400;500&display=swap');

    .brand-header {
        text-align: center;
        padding: 2.5rem 0 1.5rem;
        margin-bottom: 1.5rem;
    }
    .brand-header h1 {
        font-family: 'Cormorant Garamond', serif;
        font-weight: 300;
        font-size: 2.8rem;
        letter-spacing: 0.35em;
        color: #f0f0f0;
        margin: 0;
    }
    .brand-header p {
        font-size: 0.8rem;
        letter-spacing: 0.25em;
        color: #999;
        margin-top: 0.4rem;
        text-transform: uppercase;
    }
    .gold-rule {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #c8a96e, transparent);
        margin: 0.5rem auto 0;
        width: 180px;
    }
    .copy-card {
        background: #1a1a1a;
        border: 1px solid #2e2e2e;
        border-left: 3px solid #c8a96e;
        padding: 1.75rem 2rem;
        border-radius: 3px;
        font-family: 'Cormorant Garamond', serif;
        font-size: 1.08rem;
        line-height: 1.85;
        color: #e8e4dc;
        white-space: pre-wrap;
    }
    .section-label {
        font-size: 0.68rem;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        color: #c8a96e;
        margin-bottom: 0.75rem;
        font-family: 'Inter', sans-serif;
        font-weight: 500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="brand-header">
        <svg width="72" height="72" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"
             style="margin-bottom: 0.75rem;">
            <circle cx="50" cy="50" r="47" fill="none" stroke="#c8a96e" stroke-width="2.5"/>
            <circle cx="50" cy="50" r="42" fill="none" stroke="#c8a96e" stroke-width="0.5" opacity="0.4"/>
            <polygon points="50,12 64,43 87,69 50,57 13,69 36,43"
                     fill="#c8a96e" opacity="0.92"/>
        </svg>
        <h1>MERCEDES-BENZ</h1>
        <p>Brand Voice Agent</p>
        <div class="gold-rule"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Layout ────────────────────────────────────────────────────────────────────
left, right = st.columns([1, 1], gap="large")

with left:
    st.markdown('<p class="section-label">Your Brief</p>', unsafe_allow_html=True)
    brief = st.text_area(
        "Brief",
        placeholder=(
            "Example: Write a launch ad for the new EQS 580 4MATIC+.\n"
            "Target: affluent professionals, 40–60, urban.\n"
            "Format: full-page magazine spread.\n"
            "Key points: silent cabin, 350-mile range, augmented HUD."
        ),
        height=220,
        label_visibility="collapsed",
    )

    with st.expander("Options", expanded=False):
        use_tavily = st.checkbox(
            "Include live web research (Tavily)",
            value=True,
            help="Requires TAVILY_API_KEY in .env",
        )
        copy_format = st.selectbox(
            "Copy format",
            ["Magazine Ad", "Social Media Post", "Email Campaign", "Press Release", "Product Page"],
        )

    generate = st.button("Generate On-Brand Copy", type="primary", use_container_width=True)

with right:
    st.markdown('<p class="section-label">Generated Copy</p>', unsafe_allow_html=True)
    output_placeholder = st.empty()
    output_placeholder.info("Enter a brief and click Generate to see your copy here.")

# ── Pipeline execution ────────────────────────────────────────────────────────
if generate:
    if not brief.strip():
        st.warning("Please enter a brief before generating.")
    else:
        enriched_brief = f"Format: {copy_format}\n\n{brief.strip()}"

        try:
            import os
            from src.graph.pipeline import pipeline

            if not use_tavily:
                os.environ["TAVILY_API_KEY"] = ""

            with st.spinner("Generating on-brand copy..."):
                result = pipeline.invoke(
                    {
                        "brief": enriched_brief,
                        "research_docs": [],
                        "brand_rules": "",
                        "generated_copy": "",
                        "status": "",
                    }
                )

            st.session_state["result"] = result

        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

# ── Output rendering ──────────────────────────────────────────────────────────
if "result" in st.session_state:
    result = st.session_state["result"]
    generated_copy: str = result.get("generated_copy", "")
    brand_rules: str = result.get("brand_rules", "")
    research_docs: list = result.get("research_docs", [])

    with right:
        output_placeholder.empty()
        if generated_copy:
            st.markdown(generated_copy)
            st.download_button(
                label="Download Copy (.txt)",
                data=generated_copy,
                file_name="mercedes_copy.txt",
                mime="text/plain",
                use_container_width=True,
            )
        else:
            st.info("No copy was generated. Check your API keys in .env")

        with st.expander("Brand Voice Analysis", expanded=False):
            st.markdown(brand_rules or "Not available.")

        with st.expander("Research Summary", expanded=False):
            st.write(f"Documents analyzed: {len(research_docs)}")
            for i, doc in enumerate(research_docs[:5], 1):
                st.caption(f"**Excerpt {i}:** {doc[:300]}{'...' if len(doc) > 300 else ''}")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align:center; margin-top:3rem; padding-top:1.5rem;
                border-top:1px solid #2a2a2a; color:#555; font-size:0.72rem;
                letter-spacing:0.1em;">
        MERCEDES-BENZ BRAND VOICE AGENT &nbsp;·&nbsp;
        LangGraph &nbsp;·&nbsp; Groq LLaMA &nbsp;·&nbsp; FAISS &nbsp;·&nbsp; Tavily
    </div>
    """,
    unsafe_allow_html=True,
)
