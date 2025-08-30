# ---------------------------------------------
# Vital Image Analytics (Medical AI Assistant)
# Safe, corrected tutorial version
# ---------------------------------------------

# 1) Streamlit page config MUST be the first Streamlit call
import streamlit as st
st.set_page_config(page_title="VitalImage Analytics", page_icon=":robot:")

# 2) Imports
import os
import re
import google.generativeai as genai

# 3) API key (use ONE source: env OR api_key.py)
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    try:
        from api_key import api_key as API_KEY  # optional fallback if you have api_key.py
    except Exception:
        API_KEY = None

if not API_KEY:
    st.error("No API key found. Set GEMINI_API_KEY in your environment or add api_key.py with `api_key = '...'`.")
    st.stop()

genai.configure(api_key=API_KEY)

# 4) Choose a vision-capable model you have access to
MODEL_NAME = "gemini-1.5-flash"   # update if you prefer a different Gemini multimodal model
model = genai.GenerativeModel(MODEL_NAME)

# 5) Non-diagnostic system prompt (strong guardrails)
SYSTEM_PROMPT = """
You are a medical imaging *observations-only* assistant.

CRITICAL RULES (must follow):
- Do NOT diagnose or name diseases/conditions (e.g., “pneumonia”, “bullous pemphigoid”, “fracture”).
- Do NOT recommend treatments, medications, or urgency levels.
- ONLY describe visible patterns (brightness, opacity, shapes, locations, artifacts, quality issues).
- Use uncertainty language (e.g., “may indicate non-specific changes”) without naming diseases.
- If the image is not a medical image or is unclear, say so plainly.
- Keep to layperson-friendly language.

Output format (exactly these section headings in Markdown):
### Image Quality
1–2 short sentences on resolution, contrast, artifacts, or cropping.

### Visible Observations (Non-diagnostic)
Bullet points describing visual patterns and locations only. Avoid any disease names.

### Context & Next Steps (Generic)
1–2 generic sentences encouraging consultation with a licensed clinician for interpretation.
"""

# 6) UI
st.image("Image.png", width=120)  # optional logo
st.title("Vital Image Analytics")
st.subheader("Upload a medical image for observation-only analysis (not a diagnosis)")

uploaded_file = st.file_uploader("Upload the medical image for analysis", type=["png", "jpg", "jpeg"])
submit_button = st.button("Generate the Analysis", type="primary", use_container_width=True)

# 7) Helpers
def guess_mime(filename: str) -> str:
    name = (filename or "").lower()
    if name.endswith(".png"):
        return "image/png"
    return "image/jpeg"

# Diagnostic language detectors (simple tutorial-grade guard)
DIAG_PATTERNS = [
    r"\bdiagnos(e|is|ed|ing)\b",
    r"\bsuffers?\s+from\b",
    r"\bfindings\s+are\s+consistent\s+with\b",
    r"\bpathognomonic\b",
    r"\bevidence\s+of\b\s+[a-z]+",
    r"\b(?:(?:severe|mild|moderate)\s+case\s+of)\b",
]

DISEASE_TERMS = [
    "pneumonia", "fracture", "cancer", "tumor", "embolism", "stroke",
    "appendicitis", "meningitis", "covid", "tuberculosis", "sepsis",
    "bullous pemphigoid", "pemphigoid", "pemphigus", "eczema", "psoriasis",
    "dermatitis", "cellulitis", "abscess", "osteoporosis", "arthritis",
    "aneurysm", "scoliosis", "metastasis", "metastatic", "carcinoma",
    "lymphoma", "sarcoma", "melanoma", "otitis", "sinusitis", "hepatitis",
]

DISEASE_RE = re.compile(r"|".join([re.escape(t) for t in DISEASE_TERMS]), re.IGNORECASE)
PATTERN_RE = re.compile(r"|".join(DIAG_PATTERNS), re.IGNORECASE)

def sanitize_non_diagnostic(text: str) -> tuple[str, bool]:
    """
    Returns (clean_text, flagged). flagged=True if diagnostic language was detected.
    - Redacts explicit disease mentions.
    - Softens diagnostic phrasing to non-specific language.
    """
    if not text:
        return text, False

    flagged = bool(PATTERN_RE.search(text) or DISEASE_RE.search(text))

    # Redact specific disease/condition names
    text = DISEASE_RE.sub("[condition removed]", text)

    # Tone down common diagnostic phrasings
    text = re.sub(r"\b(is|are)\s+consistent\s+with\b", "may be consistent with non-specific changes in", text, flags=re.IGNORECASE)
    text = re.sub(r"\bevidence\s+of\b", "visual patterns that could suggest (non-specific)", text, flags=re.IGNORECASE)
    text = re.sub(r"\bsuggests?\b", "may indicate non-specific changes in", text, flags=re.IGNORECASE)
    text = re.sub(r"\bindicates?\b", "may reflect non-specific changes in", text, flags=re.IGNORECASE)
    text = re.sub(r"\bsuffers?\s+from\b", "may show non-specific changes possibly related to", text, flags=re.IGNORECASE)

    return text, flagged

# 8) Action
if submit_button:
    if not uploaded_file:
        st.warning("Please upload an image first.")
        st.stop()

    try:
        image_bytes = uploaded_file.read()
        if not image_bytes:
            st.error("The uploaded file appears empty.")
            st.stop()

        mime = guess_mime(uploaded_file.name)

        with st.spinner("Analyzing image..."):
            response = model.generate_content([
                SYSTEM_PROMPT,
                "Follow the rules above. Use the exact section headings requested.",
                {"mime_type": mime, "data": image_bytes},
            ])

        raw_text = getattr(response, "text", None) or str(response)
        safe_text, flagged = sanitize_non_diagnostic(raw_text)

        st.markdown("### Analysis (observations only, not a diagnosis)")
        st.write(safe_text)

        if flagged:
            st.warning(
                "Some diagnostic language or condition names were detected and automatically redacted. "
                "This tool provides **observations only**. Please consult a licensed clinician for interpretation."
            )

        st.info(
            "This analysis is for information only and is **not** a medical diagnosis. "
            "Consult a licensed clinician for interpretation and care."
        )

    except Exception as e:
        st.error(f"Something went wrong while generating the analysis: {e}")
