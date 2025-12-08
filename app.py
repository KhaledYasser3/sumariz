import streamlit as st
import requests
import pdfplumber
from io import BytesIO

API_URL = "https://khaled314-summarizer-api.hf.space/summarize"

st.set_page_config(
    page_title="AI Summarizer",
    page_icon="🧠",
    layout="wide",
)

# ================= STYLE ==============
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #0c0c1e 0%, #1a1a2e 50%, #16213e 100%);
}
.main > div {
    padding-top: 20px;
}
textarea {
    background-color: #ffffff !important;
    color: black !important;
}
.block-container {
    max-width: 1200px;
}
.summary-box {
    padding: 20px;
    background: rgba(255,255,255,0.08);
    border-radius: 16px;
    color: white;
    border: 1px solid rgba(255,255,255,0.1);
}
</style>
""", unsafe_allow_html=True)

# ============== HEADER =============
st.markdown("<h1 style='text-align:center; color:white;'>✨ AI Text & PDF Summarizer ✨</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#a8b2d1;'>Streamlit Version</p>", unsafe_allow_html=True)


# ============= TABS =============
tab1, tab2 = st.tabs(["📝 Text Summarizer", "📄 PDF Summarizer"])

# ================= TEXT SUMMARIZER ==================
with tab1:
    st.subheader("Enter your text")
    text_input = st.text_area("Text", height=250, placeholder="Type your text here...")

    if st.button("🚀 Summarize Text"):
        if len(text_input.strip()) < 10:
            st.error("Enter a longer text.")
        else:
            with st.spinner("Summarizing..."):
                res = requests.post(API_URL, json={"text": text_input})
                out = res.json()

                if "summary" in out:
                    st.success("Summary generated!")
                    st.markdown(f"<div class='summary-box'>{out['summary']}</div>", unsafe_allow_html=True)
                else:
                    st.error("Error: API didn't return summary.")

# ================= PDF SUMMARIZER ==================
with tab2:
    uploaded_pdf = st.file_uploader("Upload PDF File", type=["pdf"])

    if uploaded_pdf:
        st.info("PDF uploaded successfully!")
        pdf_bytes = uploaded_pdf.read()

        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
            extracted = ""
            for page in pdf.pages:
                extracted += page.extract_text() + "\n"

        st.write("📄 *Text extracted! Ready to summarize.*")

        if st.button("🚀 Summarize PDF"):
            with st.spinner("Summarizing PDF..."):
                res = requests.post(API_URL, json={"text": extracted})
                out = res.json()

                if "summary" in out:
                    st.success("PDF Summary Generated!")
                    st.markdown(f"<div class='summary-box'>{out['summary']}</div>", unsafe_allow_html=True)
                else:
                    st.error("Error summarizing PDF.")

