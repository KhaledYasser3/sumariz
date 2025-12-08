import streamlit as st
import requests
import pdfplumber
from io import BytesIO
import base64

API_URL = "https://khaled314-summarizer-api.hf.space/summarize"

# ========== PAGE CONFIG ==========
st.set_page_config(
    page_title="AI Summarizer",
    page_icon="🧠",
    layout="wide"
)

# ========== CUSTOM CSS ==========
st.markdown("""
<style>

body {
    background: linear-gradient(135deg, #0c0c1e 0%, #1a1a2e 50%, #16213e 100%) !important;
    color: white !important;
}

.sidebar .sidebar-content {
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(20px);
}

h1 {
    text-align: center;
    font-size: 40px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    color: transparent;
}

textarea {
    background: rgba(255,255,255,0.1) !important;
    color: white !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
}

.summary-box {
    background: rgba(255,255,255,0.08);
    padding: 20px;
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.1);
    color: white;
}

.upload-box {
    padding: 40px;
    text-align: center;
    border: 2px dashed rgba(255,255,255,0.2);
    border-radius: 15px;
    backdrop-filter: blur(10px);
}

.success {
    border-left: 4px solid #51cf66;
    padding-left: 10px;
}

</style>
""", unsafe_allow_html=True)

# TITLE
st.markdown("<h1>✨ AI Summarizer – Streamlit Edition ✨</h1>", unsafe_allow_html=True)
st.write("### **Advanced summarization for Text & PDF using your HuggingFace API**")

# ========== SIDEBAR ==========
st.sidebar.title("📌 Navigation")
page = st.sidebar.radio("Go to:", ["📝 Text Summarizer", "📄 PDF Summarizer", "📜 History", "⚙️ Settings", "ℹ️ About"])

# LOCAL STORAGE-LIKE SIMULATION
if "history" not in st.session_state:
    st.session_state.history = []

# ========== TEXT SUMMARIZER ==========
if page == "📝 Text Summarizer":
    st.subheader("Enter your text")
    text = st.text_area("Write your text here:", height=250)

    if st.button("🚀 Summarize Text"):
        if not text.strip():
            st.error("Please enter text first!")
        else:
            with st.spinner("Summarizing..."):
                r = requests.post(API_URL, json={"text": text})
                data = r.json()

                if "summary" in data:
                    st.session_state.history.append(("Text", text[:120], data["summary"]))

                    st.success("Summary Generated!")
                    st.markdown(f"<div class='summary-box success'>{data['summary']}</div>", 
                                unsafe_allow_html=True)
                else:
                    st.error("API Error. Try again later.")

# ========== PDF SUMMARIZER ==========
if page == "📄 PDF Summarizer":
    st.subheader("Upload your PDF")

    uploaded_file = st.file_uploader("Choose a PDF", type="pdf")

    if uploaded_file:
        st.info("📄 PDF Uploaded Successfully!")

        with pdfplumber.open(BytesIO(uploaded_file.read())) as pdf:
            extracted = ""
            for p in pdf.pages:
                extracted += p.extract_text() + "\n"

        st.success("Text Extracted!")

        if st.button("🚀 Summarize PDF"):
            with st.spinner("Summarizing PDF..."):
                r = requests.post(API_URL, json={"text": extracted})
                data = r.json()

                if "summary" in data:
                    st.session_state.history.append(
                        ("PDF", uploaded_file.name, data["summary"])
                    )
                    st.markdown(f"<div class='summary-box success'>{data['summary']}</div>", 
                                unsafe_allow_html=True)
                else:
                    st.error("API Error.")

# ========== HISTORY ==========
if page == "📜 History":
    st.subheader("Your Summaries")

    if len(st.session_state.history) == 0:
        st.info("No history yet. Start summarizing!")
    else:
        for item in st.session_state.history[::-1]:
            input_type, input_preview, summary = item
            st.markdown(f"""
            <div class='summary-box'>
                <b style='color:#667eea;'>{input_type}</b><br>
                <small style='opacity:0.6'>Input: {input_preview}</small>
                <hr>
                {summary}
            </div>
            <br>
            """, unsafe_allow_html=True)

        if st.button("🗑 Clear History"):
            st.session_state.history = []
            st.success("History cleared!")

# ========== SETTINGS ==========
if page == "⚙️ Settings":
    st.subheader("Settings")

    dark = st.checkbox("Enable Dark Mode", value=True)
    notif = st.checkbox("Enable Notifications")
    autoSave = st.checkbox("Auto Save History", value=True)

    st.success("Settings saved automatically!")

# ========== ABOUT ==========
if page == "ℹ️ About":
    st.subheader("About this Project")

    st.markdown("""
    ### 🔥 AI Summarizer  
    Converts long content into short, meaningful summaries.

    **Features:**
    - Text summarization  
    - PDF summarization  
    - History tracking  
    - Smooth UI  
    - API powered by HuggingFace  

    **Developer:** Khaled 🧠  
    """)

