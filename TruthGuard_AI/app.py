import streamlit as st
from core.detector import analyze_text
from core.extractor import extract_article
from core.factcheck import search_fact_checks
from core.history import save_result, load_history, clear_history
from datetime import datetime

st.set_page_config(page_title="TruthGuard AI", page_icon="🛡️", layout="wide")
st.markdown("""
<style>
.main {background: #0b1220;}
.block-container {padding-top: 1.6rem; max-width: 1180px;}
.hero {padding: 1.5rem 1.8rem; border: 1px solid #26354d; border-radius: 18px;
background: linear-gradient(120deg,#111d33,#172943); margin-bottom: 1.2rem;}
.hero h1 {font-size: 2.25rem; margin: 0; color: #f3f7ff;}
.hero p {color: #b8c8df; margin: .45rem 0 0;}
.small-muted {color:#9aabc3; font-size:.88rem;}
.result {padding: 1rem 1.2rem; border-radius: 14px; border:1px solid #34445d;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🛡️ TruthGuard AI")
    page = st.radio("Navigation", ["Analyze News", "Dashboard & History", "About"])
    st.divider()
    st.caption("AI-assisted misinformation screening")
    st.caption("Model downloads on first use. Internet required for model setup.")

if page == "Analyze News":
    st.markdown('<div class="hero"><h1>TruthGuard AI</h1><p>AI-powered news screening with transparent signals and fact-check discovery.</p></div>', unsafe_allow_html=True)
    left, right = st.columns([1.5, 1])
    with left:
        mode = st.radio("Input type", ["Paste article", "News URL"], horizontal=True)
        if mode == "Paste article":
            text = st.text_area("Paste the headline and article text", height=260,
                placeholder="Paste the complete news article here...")
            source_url = ""
        else:
            source_url = st.text_input("Article URL", placeholder="https://example.com/news/article")
            text = ""
            if st.button("Fetch article", type="secondary"):
                try:
                    extracted = extract_article(source_url)
                    st.session_state["fetched_text"] = extracted
                    st.success("Article text extracted. Review it below before analysis.")
                except Exception as e:
                    st.error(f"Could not extract article: {e}")
            text = st.text_area("Extracted article text (editable)", value=st.session_state.get("fetched_text", ""), height=220)
    with right:
        st.subheader("What this checks")
        st.markdown("- Transformer-based text classification\n- Sensational / manipulative language signals\n- Basic source and article completeness checks\n- Optional external fact-check search")
        st.info("A language model detects patterns in writing; it does not independently prove whether an event happened.")
        st.markdown('<p class="small-muted">Best results: paste the full article, not only a short headline. English model; other languages may be unreliable.</p>', unsafe_allow_html=True)

    if st.button("🔎 Analyze credibility", type="primary", use_container_width=True):
        if len(text.strip()) < 80:
            st.warning("Please provide at least 80 characters (preferably the full article).")
        else:
            with st.spinner("Loading AI model and analyzing the article... First run may download model files."):
                result = analyze_text(text)
                result["source_url"] = source_url
                result["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                save_result(result, text[:500])
                st.session_state["latest_result"] = result

    result = st.session_state.get("latest_result")
    if result:
        st.divider()
        st.subheader("Analysis result")
        label = result["label"]
        if label == "LIKELY FAKE":
            st.error(f"⚠️ {label}")
        elif label == "LIKELY REAL":
            st.success(f"✅ {label}")
        else:
            st.warning(f"🟡 {label}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Model confidence", f'{result["confidence"]:.1%}')
        c2.metric("Risk signals", str(result["risk_score"]) + "/100")
        c3.metric("Text length", f'{result["word_count"]} words')
        st.progress(min(max(result["confidence"], 0), 1))
        st.caption(result["summary"])
        with st.expander("Why did the system flag this?", expanded=True):
            for item in result["signals"]:
                st.write("• " + item)
        st.caption("Model: " + result["model_name"] + " | " + result["model_note"])
        st.warning("This is a screening result, not a fact verdict. Verify important claims with primary sources and trusted news organisations.")
        if st.button("Find related fact-checks"):
            with st.spinner("Searching public fact-check records..."):
                checks = search_fact_checks(text)
            if checks:
                for check in checks:
                    st.markdown(f"**{check.get('text','Fact-check')}**  \n{check.get('publisher','')} · {check.get('claimReviewDate','')}  \n[Open fact-check]({check.get('url','#')})")
            else:
                st.info("No matching fact-checks found, or the Fact Check API key is not configured. This does not mean the claim is true.")

elif page == "Dashboard & History":
    st.title("📊 Analysis dashboard")
    history = load_history()
    if history:
        a,b,c = st.columns(3)
        a.metric("Articles analyzed", len(history))
        a.metric("Likely fake", sum(x.get("label") == "LIKELY FAKE" for x in history))
        c.metric("Needs review", sum(x.get("label") == "NEEDS REVIEW" for x in history))
        st.dataframe([{"Date":x.get("created_at"),"Result":x.get("label"),"Confidence":f'{x.get("confidence",0):.1%}',"Risk":x.get("risk_score")} for x in history], use_container_width=True)
        if st.button("Clear local history"):
            clear_history()
            st.rerun()
    else:
        st.info("No analyses yet. Run an article through Analyze News to populate this dashboard.")

else:
    st.title("About TruthGuard AI")
    st.markdown("""
**Purpose:** help users identify articles that deserve closer verification.

**Pipeline**
1. Input validation and article extraction.
2. Fine-tuned transformer text classification.
3. Transparent language-risk indicators.
4. Optional Google Fact Check Tools API search.
5. Local analysis history.

**Important limitations**
- The classifier learns patterns from its training data and can be wrong.
- It does not verify every factual statement against live evidence.
- Training data may be biased by topic, publisher, geography, and time period.
- A high confidence score is not proof of truth or falsehood.
- Treat breaking news, health, elections, and financial claims as high-stakes; verify with primary sources.
    """)
    st.markdown("Model card: [MYC007/Real-and-Fake-News-Detection](https://huggingface.co/MYC007/Real-and-Fake-News-Detection)")
