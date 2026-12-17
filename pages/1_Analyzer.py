import streamlit as st
import google.genai as genai
from PIL import Image
import pypdf
import os
import io
from typing import Optional
from dotenv import load_dotenv
from utils.styles import load_css, premium_sidebar, footer
from google.api_core.exceptions import ResourceExhausted
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from io import BytesIO

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Analyzer | MedeDecode",
    page_icon="🧬",
    layout="wide"
)

load_css()
premium_sidebar()

# =====================================================
# SESSION STATE FOR LOGIN
# =====================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

# =====================================================
# LOAD ENV VARIABLES
# =====================================================
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# Prefer cheaper/free-tier-friendly models first, then fall back.
PREFERRED_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-2.5-pro",
]
MODEL_NAME: Optional[str] = None
AVAILABLE_MODELS = []

# Configure Gemini only if key exists
api_ready = False
client = None
if API_KEY:
    try:
        client = genai.Client(api_key=API_KEY)
        api_ready = True
    except Exception:
        api_ready = False


def resolve_model_name() -> Optional[str]:
    """
    Pick the first available model that supports generateContent.
    Falls back to preferred names even when model listing is unavailable.
    """
    if not client:
        return None

    discovered = set()
    try:
        for model in client.models.list():
            # SDK usually returns names like "models/gemini-2.0-flash".
            model_name = getattr(model, "name", "") or ""
            short_name = model_name.split("/")[-1]
            supported_methods = getattr(model, "supported_generation_methods", []) or []

            if "generateContent" in supported_methods and short_name:
                discovered.add(short_name)
    except Exception:
        # If listing fails due to permissions/network, we still try known names.
        discovered = set()

    if discovered:
        for preferred in PREFERRED_MODELS:
            if preferred in discovered:
                return preferred

        # Last resort: return any discovered Gemini model.
        for model_name in sorted(discovered):
            if model_name.startswith("gemini-"):
                return model_name

    # Final fallback chain when list() is unavailable.
    return PREFERRED_MODELS[0]


if api_ready:
    MODEL_NAME = resolve_model_name()
    if MODEL_NAME:
        AVAILABLE_MODELS = [MODEL_NAME] + [m for m in PREFERRED_MODELS if m != MODEL_NAME]


def _is_recoverable_error(exc: Exception) -> bool:
    """Detect quota/rate-limit and model not found errors across SDK error formats."""
    message = str(exc).lower()
    keywords = [
        "resource_exhausted",
        "quota",
        "429",
        "rate limit",
        "exceeded your current quota",
        "404",
        "not found",
        "not_found"
    ]
    return any(word in message for word in keywords)


def generate_with_fallback(contents):
    """
    Try multiple models in sequence for a single request.
    If one model is quota-limited or not found, automatically try the next one.
    """
    if not client:
        return None, "❌ *Error*: Gemini client is not initialized."
    if not AVAILABLE_MODELS:
        return None, "❌ *Error*: No compatible Gemini model available for your API key/project."

    last_error = None
    for model_name in AVAILABLE_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents
            )
            return response, None
        except ResourceExhausted as exc:
            last_error = exc
            continue
        except Exception as exc:
            if _is_recoverable_error(exc):
                last_error = exc
                continue
            return None, f"❌ *Error*: {str(exc)}"

    # If all models were exhausted, return a single clear message.
    _ = last_error
    return None, (
        "❌ *API Error*\n\n"
        "All configured Gemini models failed (quota limited or model not found). "
        "Please check your Google Cloud Console for available models and quota."
    )

# =====================================================
# SESSION STATE
# =====================================================
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = ""

if "last_file" not in st.session_state:
    st.session_state.last_file = ""

if "pending_analysis" not in st.session_state:
    st.session_state.pending_analysis = None

if "save_history" not in st.session_state:
    st.session_state.save_history = True

# =====================================================
# HELPERS
# =====================================================
def create_pdf(markdown_text: str) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    for line in markdown_text.splitlines():
        line = line.strip()
        if not line:
            story.append(Spacer(1, 8))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["Heading2"]))
        elif line.startswith("# "):
            story.append(Paragraph(line[2:], styles["Heading1"]))
        else:
            story.append(Paragraph(line, styles["Normal"]))
    doc.build(story)
    return buf.getvalue()


def extract_pdf_text(file):
    """Read text from PDF safely"""
    try:
        reader = pypdf.PdfReader(file)
        text = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)

        return "\n".join(text).strip()

    except Exception:
        return ""


def build_prompt(detail, language):
    detail_map = {
        "Standard": "clear balanced explanation",
        "Child": "explanation tailored for a child patient",
        "Adult": "explanation tailored for an adult patient",   
        "Old Age": "explanation tailored for elderly patients",
        "Detailed": "deep clinical explanation",
        "Simple": "very simple patient-friendly explanation",
        "Drug Interactions": "focus on drug interactions and contraindications",
        "Pediatric Focus": "explanation focused on pediatric patients", 
        "Geriatric Focus": "explanation focused on geriatric patients",
        "Chronic Conditions": "explanation focused on chronic conditions management",
        "Pregnancy & Lactation": "explanation focused on pregnancy and lactation considerations",
        "Lifestyle & Wellness": "explanation focused on lifestyle, diet, and wellness advice",

    }

    style = detail_map.get(detail, "clear explanation")

    return f"""
You are an expert medical AI assistant.

Analyze the uploaded prescription or report.

Respond in {language}.

Use {style}.

Return markdown format using these sections:

## 💊 Medicines
## 🎯 Uses
## 📏 Dosage
## ⚠️ Side Effects
## 🚫 Warnings
## 👨‍⚕️ Summary

Rules:
- If unclear text, mention uncertain.
- Do not invent medicines.
- Keep output clean and professional.
"""


def analyze_text(text, detail, language):
    if not AVAILABLE_MODELS:
        return "❌ *Error*: No compatible Gemini model available for your API key/project."

    prompt = build_prompt(detail, language)

    try:
        response, error = generate_with_fallback(
            prompt + "\n\nPrescription Text:\n" + text
        )
        if error:
            return error
        return response.text
    except ResourceExhausted:
        return "❌ *API Quota Exceeded*\n\nYour Google Gemini API quota has been exceeded. Please check your usage in the [Google Cloud Console](https://console.cloud.google.com/) and consider upgrading your plan or waiting for the quota to reset."
    except Exception as e:
        return f"❌ *Error*: {str(e)}"


def analyze_image(img, detail, language):
    if not AVAILABLE_MODELS:
        return "❌ *Error*: No compatible Gemini model available for your API key/project."

    prompt = build_prompt(detail, language)

    # Convert PIL image to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')

    # Convert PIL image to bytes
    image_bytes = io.BytesIO()
    img.save(image_bytes, format='JPEG')
    image_bytes = image_bytes.getvalue()

    image_part = genai.types.Part(
        inline_data=genai.types.Blob(
            mime_type="image/jpeg",
            data=image_bytes
        )
    )

    try:
        response, error = generate_with_fallback([prompt, image_part])
        if error:
            return error
        return response.text
    except ResourceExhausted:
        return "❌ *API Quota Exceeded*\n\nYour Google Gemini API quota has been exceeded. Please check your usage in the [Google Cloud Console](https://console.cloud.google.com/) and consider upgrading your plan or waiting for the quota to reset."
    except Exception as e:
        return f"❌ *Error*: {str(e)}"


# =====================================================
# HEADER
# =====================================================
st.markdown(
    """
    <div class='display-title'>🧬 Prescription Analyzer</div>
    <p class='sub-text'>
        Upload prescription image or PDF and receive AI medical insights instantly.
    </p>
    """,
    unsafe_allow_html=True
)

# =====================================================
# API STATUS
# =====================================================
if api_ready:
    if MODEL_NAME:
        st.success(f"✅ Gemini API Connected ({MODEL_NAME})")
    else:
        st.warning("⚠️ Gemini API connected, but no compatible generateContent model was found.")
else:
    st.warning("⚠️ GEMINI_API_KEY not found in .env file")

# =====================================================
# LAYOUT
# =====================================================
left, right = st.columns([1, 1.2], gap="large")

# =====================================================
# LEFT PANEL
# =====================================================
with left:

    uploaded = st.file_uploader(
        "Upload Prescription",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded:
        st.success(f"Uploaded: {uploaded.name}")

        if uploaded.type != "application/pdf":
            preview = Image.open(uploaded)
            st.image(preview, width='stretch')

    detail = st.selectbox(
        "Detail Level",
        ["Standard","Child","Adult","old age", "Detailed", "Simple","Drug Interactions","Pediatric Focus","Geriatric Focus","Chronic Conditions","Pregnancy & Lactation","Lifestyle & Wellness"]
    )

    language = st.selectbox(
        "Language",
        ["English", "Hindi", "Kannada", "Tamil", "Telugu", "Bengali", "Marathi", "Gujarati", "Punjabi", "Malayalam", "Odia", "Assamese", "Maithili"]
    )

    save_history = st.checkbox("Save to history", value=st.session_state.save_history)

    run = st.button(
        "🚀 Analyze Now",
        use_container_width=True,
        disabled=not uploaded
    )

# =====================================================
# RIGHT PANEL
# =====================================================
with right:
    pending = st.session_state.pending_analysis
    auto_run_pending = (
        st.session_state.logged_in
        and isinstance(pending, dict)
        and pending.get("analyze_after_login")
    )

    if run and uploaded and not st.session_state.logged_in:
        st.session_state.pending_analysis = {
            "file_name": uploaded.name,
            "file_type": uploaded.type,
            "file_bytes": uploaded.getvalue(),
            "detail": detail,
            "language": language,
            "save_history": save_history,
            "analyze_after_login": True,
        }
        st.session_state.post_login_redirect = "pages/1_Analyzer.py"
        st.switch_page("pages/3_Login.py")

    if auto_run_pending or (uploaded and run and st.session_state.logged_in):
        if auto_run_pending:
            current_file_name = pending.get("file_name", "uploaded_file")
            current_file_type = pending.get("file_type", "")
            current_detail = pending.get("detail", detail)
            current_language = pending.get("language", language)
            current_save_history = pending.get("save_history", True)
            file_bytes = pending.get("file_bytes", b"")
        else:
            current_file_name = uploaded.name
            current_file_type = uploaded.type
            current_detail = detail
            current_language = language
            current_save_history = save_history
            file_bytes = uploaded.getvalue()

        if not api_ready:
            st.error("Gemini API key missing or invalid.")

        else:
            with st.spinner("Analyzing Prescription..."):

                try:
                    # PDF
                    if current_file_type == "application/pdf":
                        pdf_file = io.BytesIO(file_bytes)
                        text = extract_pdf_text(pdf_file)

                        if not text:
                            st.error("Unable to read text from PDF.")
                            st.stop()

                        result = analyze_text(text, current_detail, current_language)

                    # IMAGE
                    else:
                        image = Image.open(io.BytesIO(file_bytes))
                        result = analyze_image(image, current_detail, current_language)

                    st.session_state.last_result = result
                    st.session_state.last_file = current_file_name

                    if current_save_history:
                        st.session_state.history.append({
                            "file": current_file_name,
                            "report": result
                        })
                    st.session_state.pending_analysis = None

                except Exception as e:
                    msg = str(e).lower()

                    if "quota" in msg:
                        st.error("API quota exceeded.")

                    elif "api key" in msg:
                        st.error("Invalid API key.")

                    elif "404" in msg or "model" in msg:
                        st.error("Model unavailable. Please check Gemini model access for this API key/project.")

                    else:
                        st.error(str(e))

    # SHOW RESULT
    if "last_result" in st.session_state and st.session_state.last_result:
        st.markdown(st.session_state.last_result)
        st.download_button(
            label="⬇️ Download PDF",
            data=create_pdf(st.session_state.last_result),
            file_name="medical_report.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    else:
        st.info("Upload file and click Analyze")

# =====================================================
# 💬 PREMIUM AI CHATBOT
# =====================================================
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.markdown("---")

st.markdown("""
<style>
/* Title styling */
.seamless-title {
    text-align: center;
    color: #1a1a2e;
    font-size: 38px;
    font-weight: 800;
    margin-top: 50px;
    margin-bottom: 30px;
    font-family: 'Inter', sans-serif;
}
.seamless-title span {
    color: #00ffcc;
    text-shadow: 0 0 15px rgba(0, 255, 204, 0.4);
}

/* Animated Search Bar Container */
div[data-testid="stChatInput"] {
    background: transparent !important;
    padding: 0 !important;
    margin: 0 auto !important;
    max-width: 700px !important;
    position: relative;
}

div[data-testid="stChatInput"] > div {
    position: relative;
    background-color: transparent !important;
    border-radius: 50px !important;
    overflow: hidden;
    padding: 2px !important; /* width of the animated border */
    border: none !important;
    box-shadow: 0 0 20px rgba(0, 255, 204, 0.2) !important;
}

/* The spinning gradient */
div[data-testid="stChatInput"] > div::before {
    content: '';
    position: absolute;
    top: -100%; left: -100%;
    width: 300%; height: 300%;
    background: conic-gradient(transparent, transparent, transparent, transparent, #00ffcc);
    animation: rotate 3s linear infinite;
    z-index: 0;
}

/* The dark inner background */
div[data-testid="stChatInput"] > div::after {
    content: '';
    position: absolute;
    inset: 2px;
    background: #0b0c10;
    border-radius: 50px;
    z-index: 1;
}

/* Ensure children sit above the background */
div[data-testid="stChatInput"] > div > * {
    position: relative;
    z-index: 2;
}

/* Make text area background transparent so the dark inner background shows */
div[data-testid="stChatInput"] textarea {
    color: black !important;
    font-size: 18px !important;
    padding-left: 45px !important; /* Space for the magnifying glass */
    padding-right: 80px !important; /* Space for the microphone */
    background-color: transparent !important;
    border: none !important;
}

/* Magnifying Glass Icon */
div[data-testid="stChatInput"]::after {
    content: "🔍";
    position: absolute;
    left: 20px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 20px;
    color: white;
    z-index: 10;
    pointer-events: none;
    opacity: 0.8;
    filter: grayscale(100%) brightness(200%);
}

/* Microphone Icon */
div[data-testid="stChatInput"]::before {
    content: "🎤";
    position: absolute;
    right: 60px; /* left of the submit button */
    top: 50%;
    transform: translateY(-50%);
    font-size: 20px;
    color: white;
    z-index: 10;
    pointer-events: none;
    opacity: 0.8;
    filter: grayscale(100%) brightness(200%);
}

/* Style the send button icon */
div[data-testid="stChatInputSubmitButton"] {
    color: white !important;
    background-color: transparent !important;
    margin-right: 5px !important;
}
div[data-testid="stChatInputSubmitButton"] svg {
    fill: white !important;
}
div[data-testid="stChatInputSubmitButton"]:hover {
    color: #00ffcc !important;
    background-color: rgba(0, 255, 204, 0.1) !important;
    border-radius: 50% !important;
}
div[data-testid="stChatInputSubmitButton"]:hover svg {
    fill: #00ffcc !important;
}

@keyframes rotate {
    100% { transform: rotate(360deg); }
}
</style>

<div class="seamless-title">Medi-Decode<span> Chatbot</span></div>
""", unsafe_allow_html=True)

# Render Chat History
if st.session_state.chat_history:
    chat_container = st.container(height=400)
    with chat_container:
        for role, msg in st.session_state.chat_history:
            if role == "You":
                with st.chat_message("user", avatar="🧑"):
                    st.write(msg)
            else:
                with st.chat_message("assistant", avatar="🤖"):
                    st.write(msg)
    
    # Clear button underneath history
    c1, c2, c3 = st.columns([1,1,1])
    with c2:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

# The inline search bar / chat input
search_box = st.container()
with search_box:
    user_input = st.chat_input("AI Search")

if user_input:
    st.session_state.chat_history.append(("You", user_input))
    
    with st.spinner("Analyzing your query..."):
        if st.session_state.get('last_result'):
            context = f"""
            System Context:
            You are a strict medical AI assistant. The user has uploaded a prescription/medical report below.
            YOUR ONLY JOB is to answer questions STRICTLY related to this specific uploaded report.
            DO NOT answer any general knowledge questions or questions irrelevant to this report. If the user asks something unrelated to the report, politely decline and remind them to ask about the uploaded prescription.

            Prescription Details:
            {st.session_state.last_result}

            User Question:
            {user_input}

            Explain clearly for a patient in simple language.
            """
        else:
            context = f"""
            System Context:
            You are a helpful medical AI. No prescription has been uploaded yet.
            Answer the user's question as a general medical AI.

            User Question:
            {user_input}

            Explain clearly for a patient in simple language.
            """
        
        response, error = generate_with_fallback(context)
        if error:
            st.session_state.chat_history.append(("AI", error))
        else:
            st.session_state.chat_history.append(("AI", response.text))
    
    st.rerun()

# =====================================================
# HISTORY
# =====================================================
if st.session_state.history:

    st.markdown("---")
    st.markdown("## 📚 Recent History")

    for item in reversed(st.session_state.history[-5:]):
        with st.expander(item["file"]):
            st.markdown(item["report"])

# =====================================================
# FOOTER
# =====================================================
footer("Analyzer")