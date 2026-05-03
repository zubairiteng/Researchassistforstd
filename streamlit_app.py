from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from app_core.gemini_client import call_gemini
from app_core.json_utils import parse_json_object
from app_core.pdf_tools import compact_paper_context, extract_pdf_text
from app_core.scoring import heuristic_ai_detection, local_quality_snapshot

load_dotenv()

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="ResearchAssist AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .main .block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
    .ra-card {border: 1px solid rgba(127,127,127,0.18); border-radius: 18px; padding: 1.1rem; background: rgba(127,127,127,0.04);}
    .ra-small {font-size: 0.92rem; opacity: 0.82;}
    .stButton>button {border-radius: 12px; width: 100%;}
    div[data-testid="stMetricValue"] {font-size: 1.8rem;}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

if "paper_text" not in st.session_state:
    st.session_state.paper_text = ""
if "paper_filename" not in st.session_state:
    st.session_state.paper_filename = ""
if "paper_pages" not in st.session_state:
    st.session_state.paper_pages = 0


def ensure_api_key() -> bool:
    api_key = os.getenv("GEMINI_API_KEY", "") or st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
    if api_key and not os.getenv("GEMINI_API_KEY"):
        os.environ["GEMINI_API_KEY"] = api_key
    if not os.getenv("GEMINI_API_KEY"):
        st.warning("GEMINI_API_KEY missing. `.env` file mein key add karein ya Streamlit secrets mein set karein.")
        return False
    return True


def safe_ai_call(prompt: str, temperature: float = 0.35, max_tokens: int = 4096):
    if not ensure_api_key():
        return None
    try:
        with st.spinner("AI response generate ho raha hai..."):
            return call_gemini(prompt, temperature, max_tokens)
    except Exception as exc:  # noqa: BLE001
        st.error(str(exc))
        return None


def render_json(data: dict):
    st.json(data, expanded=True)
    st.download_button(
        "Download JSON",
        data=json.dumps(data, indent=2, ensure_ascii=False),
        file_name="researchassist_output.json",
        mime="application/json",
    )


with st.sidebar:
    st.title("🎓 ResearchAssist AI")
    st.caption("Streamlit-only Generative AI research workflow platform")
    st.divider()
    st.markdown("**Setup**")
    st.code("pip install -r requirements.txt\nstreamlit run streamlit_app.py", language="bash")
    st.markdown("**Required**: `GEMINI_API_KEY` in `.env`")
    st.divider()
    st.markdown("**Modules**")
    st.write("Topic Finder, Research Design, Writing Assistant, Humanizer, AI Detector, PDF Paper Scoring")

st.title("ResearchAssist AI")
st.markdown(
    "AI-powered platform for research topic selection, methodology design, academic writing support, humanizing text, AI-risk checking, and paper quality evaluation."
)

main_tabs = st.tabs([
    "📌 Topic Finder",
    "🧪 Research Design",
    "✍️ Writing Assistant",
    "🧑‍🎓 Humanizer",
    "🔎 AI Detector",
    "📄 Paper Scoring",
])

with main_tabs[0]:
    st.subheader("Research Topic Suggestions")
    c1, c2 = st.columns(2)
    with c1:
        field = st.text_input("Field / Domain", placeholder="Artificial Intelligence in Healthcare")
        interests = st.text_area("Interests", placeholder="privacy, deep learning, explainability, Pakistan healthcare context")
    with c2:
        level = st.selectbox("Research Level", ["BS", "MS", "MPhil", "PhD"], index=3)
        region = st.text_input("Region / Context", placeholder="Global / Pakistan / EU / etc.")
    if st.button("Generate Topics", type="primary", disabled=not field.strip()):
        prompt = f"""
You are ResearchAssist AI, a senior research supervisor.
Generate 8 strong research topics for a {level} scholar.
Field/domain: {field}
Interests: {interests or 'not specified'}
Region/context: {region or 'global'}

Return ONLY valid JSON with this schema:
{{
  "topics": [
    {{"title":"...", "research_gap":"...", "why_relevant":"...", "possible_methodology":"...", "novelty_score": 0, "feasibility_score": 0, "keywords":["..."]}}
  ]
}}
Scores must be 0-100.
"""
        raw = safe_ai_call(prompt, 0.55, 4096)
        if raw:
            render_json(parse_json_object(raw))

with main_tabs[1]:
    st.subheader("Complete Research Design")
    topic = st.text_input("Research Topic", key="design_topic")
    domain = st.text_input("Domain", key="design_domain")
    approach = st.selectbox("Preferred Approach", ["quantitative", "qualitative", "mixed-method", "experimental", "systematic review"], index=2)
    if st.button("Create Research Design", type="primary", disabled=not topic.strip()):
        prompt = f"""
Create a complete research design for this topic:
Topic: {topic}
Domain: {domain or 'general'}
Preferred approach: {approach}

Return ONLY valid JSON:
{{
 "problem_statement":"...",
 "aim":"...",
 "objectives":["..."],
 "research_questions":["..."],
 "hypotheses":["..."],
 "methodology":{{"design":"...", "population":"...", "sampling":"...", "data_collection":"...", "analysis_plan":"...", "tools":"..."}},
 "expected_contribution":"...",
 "limitations":"...",
 "chapter_outline":["..."]
}}
"""
        raw = safe_ai_call(prompt, 0.35, 4096)
        if raw:
            render_json(parse_json_object(raw))

with main_tabs[2]:
    st.subheader("Academic Writing Assistant")
    c1, c2 = st.columns(2)
    with c1:
        section = st.selectbox("Paper Section", ["Abstract", "Introduction", "Literature Review", "Methodology", "Results", "Discussion", "Conclusion", "Research Proposal"])
        topic_w = st.text_input("Topic", key="writing_topic")
    with c2:
        tone = st.selectbox("Tone", ["academic", "formal", "simple academic", "PhD-level", "journal style"])
        key_points = st.text_area("Key Points", height=120)
    if st.button("Generate Draft", type="primary", disabled=not topic_w.strip()):
        prompt = f"""
Write an original academic draft for the {section} section.
Topic: {topic_w}
Key points to include: {key_points}
Tone: {tone}
Rules: avoid fabricated citations, use clear academic structure, add placeholders like [Citation needed] where evidence is required.
Return markdown only.
"""
        raw = safe_ai_call(prompt, 0.4, 4096)
        if raw:
            st.markdown(raw)
            st.download_button("Download Draft", raw, file_name=f"{section.lower().replace(' ', '_')}_draft.md")

with main_tabs[3]:
    st.subheader("AI Humanizer")
    text_h = st.text_area("Paste AI-generated / robotic academic text", height=240, key="humanizer_text")
    if st.button("Humanize Text", type="primary", disabled=len(text_h.strip()) < 20):
        before = heuristic_ai_detection(text_h)
        prompt = f"""
Rewrite the text into natural, human-like academic writing while preserving meaning, technical terms, references, citations, numbers, and claims.
Do not add fake references. Reduce robotic repetition. Keep it ethical and academically acceptable.

TEXT:
{text_h}

Return only the revised text.
"""
        raw = safe_ai_call(prompt, 0.65, 4096)
        if raw:
            st.metric("Before AI-likelihood heuristic", f"{before['ai_likelihood']}%", before["label"])
            st.text_area("Humanized Output", raw, height=260)
            st.download_button("Download Humanized Text", raw, file_name="humanized_text.txt")

with main_tabs[4]:
    st.subheader("Transparent AI Detector Heuristic")
    st.info("Note: AI detectors are not guaranteed. This module gives transparent heuristic signals, not a final judgment.")
    text_d = st.text_area("Paste text for AI-likelihood check", height=240, key="detector_text")
    if st.button("Check AI Likelihood", type="primary", disabled=len(text_d.strip()) < 20):
        data = heuristic_ai_detection(text_d)
        c1, c2, c3 = st.columns(3)
        c1.metric("AI Likelihood", f"{data['ai_likelihood']}%")
        c2.metric("Words", data["word_count"])
        c3.metric("Sentences", data["sentence_count"])
        st.write("**Label:**", data["label"])
        render_json(data)

with main_tabs[5]:
    st.subheader("Upload Paper and Get Quality Score")
    uploaded = st.file_uploader("Upload text-based PDF research paper", type=["pdf"])
    if uploaded is not None:
        file_id = str(uuid.uuid4())
        pdf_path = UPLOAD_DIR / f"{file_id}_{uploaded.name}"
        pdf_path.write_bytes(uploaded.getvalue())
        try:
            text, pages = extract_pdf_text(pdf_path)
            if len(text) < 200:
                st.error("PDF se enough text extract nahi hua. Scanned image PDF ke bajaye text-based PDF upload karein.")
            else:
                st.session_state.paper_text = text
                st.session_state.paper_filename = uploaded.name
                st.session_state.paper_pages = pages
                snapshot = local_quality_snapshot(text)
                st.success(f"Uploaded: {uploaded.name} | Pages: {pages} | Characters extracted: {len(text)}")
                c1, c2, c3 = st.columns(3)
                c1.metric("Words", snapshot["word_count"])
                c2.metric("Section Score", f"{snapshot['section_score']}%")
                c3.metric("Citation Signal", f"{snapshot['citation_signal']}%")
                st.write("Sections found:", ", ".join(snapshot["sections_found"]) or "None detected")
        except Exception as exc:  # noqa: BLE001
            st.error(f"PDF processing error: {exc}")

    if st.session_state.paper_text:
        st.divider()
        st.write(f"Current paper: **{st.session_state.paper_filename}** ({st.session_state.paper_pages} pages)")
        if st.button("Generate Full Paper Score", type="primary"):
            context = compact_paper_context(st.session_state.paper_text)
            snapshot = local_quality_snapshot(st.session_state.paper_text)
            prompt = f"""
You are an academic peer-review evaluator. Evaluate the research paper below.
Be strict, transparent, and constructive. Do not invent missing information.

Local structural snapshot: {json.dumps(snapshot)}
Paper text:
{context}

Return ONLY valid JSON:
{{
 "overall_score": 0,
 "grade":"A/B/C/D",
 "summary":"...",
 "parameters": {{
   "originality":{{"score":0,"feedback":"..."}},
   "clarity":{{"score":0,"feedback":"..."}},
   "methodology_strength":{{"score":0,"feedback":"..."}},
   "literature_grounding":{{"score":0,"feedback":"..."}},
   "contribution":{{"score":0,"feedback":"..."}},
   "structure_formatting":{{"score":0,"feedback":"..."}},
   "academic_language":{{"score":0,"feedback":"..."}}
 }},
 "major_strengths":["..."],
 "critical_issues":["..."],
 "improvement_plan":["..."],
 "possible_plagiarism_or_ai_risk":"...",
 "recommended_next_steps":["..."]
}}
All scores must be 0-100.
"""
            raw = safe_ai_call(prompt, 0.2, 8192)
            if raw:
                data = parse_json_object(raw)
                data["local_snapshot"] = snapshot
                if "overall_score" in data:
                    st.metric("Overall Score", f"{data.get('overall_score')} / 100", f"Grade {data.get('grade', '')}")
                render_json(data)
