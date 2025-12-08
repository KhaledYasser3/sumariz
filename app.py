import streamlit as st
import requests
import PyPDF2
from io import BytesIO

# Page config
st.set_page_config(
    page_title="AI Summarizer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS to match the dark theme exactly like HTML
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #0c0c1e 0%, #1a1a2e 50%, #16213e 100%);
        color: white;
    }
    .stApp {
        background: linear-gradient(135deg, #0c0c1e 0%, #1a1a2e 50%, #16213e 100%);
    }
    .stSidebar .sidebar .sidebar-content {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    .stSidebar h2 {
        font-size: 24px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 10px;
    }
    .stSelectbox > label {
        color: #a8b2d1;
        font-weight: 500;
    }
    .stSelectbox div[role="combobox"] {
        background: rgba(102, 126, 234, 0.1);
        border-radius: 12px;
        border: none;
    }
    .stSelectbox > div > div > select {
        color: white;
        background: transparent;
    }
    .stTextArea > label {
        color: white;
        font-weight: bold;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .stTextArea > div > div > textarea {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: white !important;
        border: 2px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
        backdrop-filter: blur(10px);
    }
    .stFileUploader > label {
        color: white;
        font-weight: bold;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .stFileUploader > div > div > div {
        background-color: rgba(255, 255, 255, 0.08) !important;
        border: 2px dashed rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
        color: white !important;
        backdrop-filter: blur(10px);
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border-radius: 16px !important;
        border: none !important;
        padding: 16px !important;
        font-weight: 600 !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3) !important;
        width: 100% !important;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 35px rgba(102, 126, 234, 0.4) !important;
    }
    .metric-container {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .history-item {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        cursor: pointer;
        transition: all 0.3s ease;
    }
    .history-item:hover {
        transform: translateX(5px);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
    }
    .pdf-preview {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 15px;
        margin-bottom: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .delete-pdf {
        background: none;
        border: none;
        color: #ff6b6b;
        cursor: pointer;
        font-size: 18px;
        float: right;
    }
    .output-box {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: #e8ecf4;
        font-size: 16px;
        line-height: 1.7;
        backdrop-filter: blur(10px);
    }
</style>
""", unsafe_allow_html=True)

# API endpoint
API_URL = "https://khaled314-summarizer-api.hf.space/summarize"

# Session state for persistence
if 'history' not in st.session_state:
    st.session_state.history = []
if 'current_text_summary' not in st.session_state:
    st.session_state.current_text_summary = ""
if 'current_pdf_summary' not in st.session_state:
    st.session_state.current_pdf_summary = ""
if 'extracted_pdf_text' not in st.session_state:
    st.session_state.extracted_pdf_text = ""
if 'current_pdf_filename' not in st.session_state:
    st.session_state.current_pdf_filename = ""
if 'last_text_input' not in st.session_state:
    st.session_state.last_text_input = ""

# Sidebar exactly like HTML
with st.sidebar:
    st.markdown("<h2><i class='fas fa-robot'></i> AI Tools</h2>", unsafe_allow_html=True)
    page = st.selectbox(
        "Choose a tool:",
        ["Text Summarizer", "PDF Summarizer", "History", "Settings", "About"]
    )

# Header
st.markdown(f"<h1><i class='fas fa-robot'></i> {page}</h1>", unsafe_allow_html=True)
st.markdown(f"<p style='color: #a8b2d1; font-size: 16px;'>{page} powered by cutting-edge AI technology</p>", unsafe_allow_html=True)

if page == "Text Summarizer":
    st.markdown("<label><i class='fas fa-edit'></i> Enter your text</label>", unsafe_allow_html=True)
    
    # Input
    text_input = st.text_area(
        "",
        value=st.session_state.last_text_input,
        placeholder="Type your text here...",
        height=300,
        key="text_input"
    )
    st.session_state.last_text_input = text_input  # Save input
    
    # Button
    if st.button("<i class='fas fa-magic'></i> Summarize Text", key="text_btn", help=""):
        if text_input:
            with st.spinner("<i class='fas fa-spinner'></i> Summarizing with AI..."):
                try:
                    response = requests.post(
                        API_URL,
                        json={"text": text_input},
                        headers={"Content-Type": "application/json"}
                    )
                    data = response.json()
                    if "summary" in data:
                        st.session_state.current_text_summary = data["summary"]
                        st.success("✅ Summary generated!")
                        st.markdown("<div class='output-box'><i class='fas fa-lightbulb'></i> Summary</div>", unsafe_allow_html=True)
                        st.markdown(data["summary"])
                        # Add to history
                        st.session_state.history.insert(0, {
                            'type': 'text',
                            'input': text_input[:100] + '...' if len(text_input) > 100 else text_input,
                            'summary': data["summary"],
                            'timestamp': ''
                        })
                    else:
                        st.error("❌ An error occurred during summarization. Please try again.")
                except Exception as e:
                    st.error(f"❌ Connection error: {str(e)}")
        else:
            st.warning("❗ Please enter some text first.")
    
    # Load saved summary
    if st.session_state.current_text_summary:
        st.markdown("<div class='output-box'><i class='fas fa-lightbulb'></i> Saved Summary</div>", unsafe_allow_html=True)
        st.markdown(st.session_state.current_text_summary)

elif page == "PDF Summarizer":
    st.markdown("<label><i class='fas fa-file-pdf'></i> Upload PDF</label>", unsafe_allow_html=True)
    
    # File uploader
    uploaded_file = st.file_uploader(
        "",
        type="pdf",
        key="pdf_uploader",
        help="Click to upload PDF or drag & drop"
    )
    
    # PDF Preview
    if st.session_state.current_pdf_filename and uploaded_file is None:
        st.markdown(f"<div class='pdf-preview'><div style='display: flex; justify-content: space-between;'><span><i class='fas fa-file-pdf'></i> {st.session_state.current_pdf_filename}</span><button class='delete-pdf' onclick='this.parentElement.parentElement.style.display=\"none\";'><i class='fas fa-trash'></i></button></div></div>", unsafe_allow_html=True)
    
    # Extract button
    if uploaded_file is not None:
        if st.button("📖 Extract Text", key="extract_btn"):
            try:
                pdf_reader = PyPDF2.PdfReader(BytesIO(uploaded_file.read()))
                extracted_text = ""
                for page in pdf_reader.pages:
                    extracted_text += page.extract_text() + "\n"
                
                st.session_state.extracted_pdf_text = extracted_text
                st.session_state.current_pdf_filename = uploaded_file.name
                char_count = len(extracted_text)
                st.success(f"✅ PDF extracted successfully! ({char_count:,} characters)")
                st.metric("Character Count", f"{char_count:,}")
            except Exception as e:
                st.error(f"❌ Error reading PDF: {str(e)}")
        
        # Show extracted text preview if available
        if st.session_state.extracted_pdf_text:
            st.text_area(
                "Extracted Text (Preview)",
                value=st.session_state.extracted_pdf_text[:2000] + "..." if len(st.session_state.extracted_pdf_text) > 2000 else st.session_state.extracted_pdf_text,
                height=200,
                disabled=True
            )
            
            # Summarize button
            if st.button("<i class='fas fa-magic'></i> Summarize PDF", key="pdf_btn"):
                with st.spinner("<i class='fas fa-spinner'></i> Summarizing PDF with AI..."):
                    try:
                        response = requests.post(
                            API_URL,
                            json={"text": st.session_state.extracted_pdf_text},
                            headers={"Content-Type": "application/json"}
                        )
                        data = response.json()
                        if "summary" in data:
                            st.session_state.current_pdf_summary = data["summary"]
                            st.success("✅ Summary generated!")
                            st.markdown("<div class='output-box'><i class='fas fa-lightbulb'></i> Summary</div>", unsafe_allow_html=True)
                            st.markdown(data["summary"])
                            # Add to history
                            st.session_state.history.insert(0, {
                                'type': 'pdf',
                                'input': f"{st.session_state.current_pdf_filename} ({len(st.session_state.extracted_pdf_text):,} chars)",
                                'summary': data["summary"],
                                'timestamp': ''
                            })
                        else:
                            st.error("❌ An error occurred during summarization. Please try again.")
                    except Exception as e:
                        st.error(f"❌ Connection error: {str(e)}")
    
    # Load saved summary
    if st.session_state.current_pdf_summary:
        st.markdown("<div class='output-box'><i class='fas fa-lightbulb'></i> Saved Summary</div>", unsafe_allow_html=True)
        st.markdown(st.session_state.current_pdf_summary)

elif page == "History":
    st.markdown("<div class='output-box'><i class='fas fa-history'></i> Summarization History</div>", unsafe_allow_html=True)
    
    # Display history
    if not st.session_state.history:
        st.info("No history yet. Start summarizing to see your past results here.")
    else:
        for idx, item in enumerate(st.session_state.history[:20]):  # Limit to 20
            with st.container():
                st.markdown(f"""
                <div class='history-item'>
                    <div style='display: flex; justify-content: space-between;'>
                        <h4><i class='fas fa-edit' if {item['type'] == 'text'} else 'fas fa-file-pdf'></i> {item['type'].upper()} Summary</h4>
                        <div>
                            <button style='background: rgba(102, 126, 234, 0.2); border: none; color: #667eea; padding: 4px 8px; border-radius: 4px; cursor: pointer; margin-left: 8px;'><i class='fas fa-copy'></i> Copy</button>
                            <button style='background: none; border: none; color: #ff6b6b; cursor: pointer;'><i class='fas fa-trash'></i></button>
                        </div>
                    </div>
                    <p style='font-size: 12px; color: #a8b2d1;'>{item['timestamp'] or 'Recent'}</p>
                    <p style='font-size: 13px; color: #a8b2d1; font-style: italic;'>Input: {item['input']}</p>
                    <div style='font-size: 14px; line-height: 1.5; color: #e8ecf4; border-left: 3px solid #667eea; padding-left: 10px;'>{item['summary']}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"🔄 Restore {item['type']}", key=f"restore_{idx}"):
                    if item['type'] == 'text':
                        st.session_state.current_text_summary = item['summary']
                    else:
                        st.session_state.current_pdf_summary = item['summary']
                        st.session_state.current_pdf_filename = item['input'].split(' (')[0]
                    st.success(f"Restored {item['type']} summary!")
                    st.rerun()
    
    # Clear history
    if st.button("🗑️ Clear All History"):
        if st.session_state.history:
            st.session_state.history = []
            st.success("History cleared!")
            st.rerun()

elif page == "Settings":
    st.markdown("<div class='output-box'><i class='fas fa-cog'></i> Settings</div>", unsafe_allow_html=True)
    st.markdown("### Customize your experience")
    
    # Settings checkboxes
    dark_mode = st.checkbox("Dark Mode", value=True, key="dark_mode")
    auto_save = st.checkbox("Auto-Save History", value=True, key="auto_save")
    notifications = st.checkbox("Enable Notifications", value=False, key="notifications")
    
    if st.button("<i class='fas fa-save'></i> Save Settings"):
        st.success("Settings saved!")

elif page == "About":
    st.markdown("<div class='output-box'><i class='fas fa-info-circle'></i> About</div>", unsafe_allow_html=True)
    st.markdown("""
    ### AI Summarizer
    Elite AI Summarizer is a powerful tool designed to condense long texts and PDF documents into concise, insightful summaries using advanced AI models.
    
    **Features:**
    - Text summarization with one click.
    - PDF upload and extraction for easy handling.
    - Local history to track your summaries.
    - Settings for customization.
    
    Powered by Hugging Face API and built with Streamlit. Version 1.2.0
    
    © 2025 AI Tools. All rights reserved.
    """)

# Footer
st.markdown("---")
st.markdown("**Powered by xAI & Streamlit** | API: Hugging Face Space")
