import streamlit as st
import requests
import PyPDF2
from io import BytesIO

# Page config
st.set_page_config(
    page_title="AI Summarizer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"  # Collapse sidebar since no longer needed
)

# Custom CSS to match the dark theme and animations
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #0c0c1e 0%, #1a1a2e 50%, #16213e 100%);
        color: white;
    }
    .stApp {
        background: linear-gradient(135deg, #0c0c1e 0%, #1a1a2e 50%, #16213e 100%);
    }
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: 16px !important;
        padding: 8px !important;
        gap: 8px !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border: none !important;
        color: #a8b2d1 !important;
        padding: 12px 20px !important;
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #ffffff !important;
        background: rgba(102, 126, 234, 0.1) !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        color: #667eea !important;
        background: rgba(102, 126, 234, 0.2) !important;
    }
    .stTextArea > label {
        color: white;
        font-weight: bold;
    }
    .stTextArea > div > div > textarea {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: white !important;
        border: 2px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
    }
    .stFileUploader > label {
        color: white;
        font-weight: bold;
    }
    .stFileUploader > div > div > div {
        background-color: rgba(255, 255, 255, 0.08) !important;
        border: 2px dashed rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
        color: white !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border-radius: 16px !important;
        border: none !important;
        padding: 10px 20px !important;
        font-weight: bold !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3) !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%) !important;
        transform: translateY(-2px) !important;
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

# Tabs for all sections visible
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📝 Text Summarizer", "📄 PDF Summarizer", "📚 History", "⚙️ Settings", "ℹ️ About"])

with tab1:
    st.markdown("### Advanced summarization powered by cutting-edge AI technology")
    
    # Input
    text_input = st.text_area(
        "Enter your text",
        value=st.session_state.last_text_input,
        placeholder="Type your text here...",
        height=300,
        key="text_input"
    )
    st.session_state.last_text_input = text_input  # Save input
    
    # Button
    if st.button("✨ Summarize Text", key="text_btn"):
        if text_input:
            with st.spinner("Summarizing with AI..."):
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
                        st.markdown("### Summary")
                        st.write(data["summary"])
                        # Add to history
                        st.session_state.history.insert(0, {
                            'type': 'text',
                            'input': text_input[:100] + '...' if len(text_input) > 100 else text_input,
                            'summary': data["summary"],
                            'timestamp': st.session_state.get('timestamp', '')
                        })
                    else:
                        st.error("❌ An error occurred during summarization. Please try again.")
                except Exception as e:
                    st.error(f"❌ Connection error: {str(e)}")
        else:
            st.warning("❗ Please enter some text first.")
    
    # Load saved summary
    if st.session_state.current_text_summary:
        st.markdown("### Saved Summary")
        st.write(st.session_state.current_text_summary)

with tab2:
    st.markdown("### Upload and summarize PDF documents with AI")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type="pdf",
        key="pdf_uploader",
        help="Upload a PDF to extract and summarize its content."
    )
    
    # PDF Preview
    if st.session_state.current_pdf_filename and uploaded_file is None:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"**<i class='fas fa-file-pdf'></i> {st.session_state.current_pdf_filename}**", unsafe_allow_html=True)
        with col2:
            if st.button("🗑️ Delete", key="delete_pdf"):
                st.session_state.extracted_pdf_text = ""
                st.session_state.current_pdf_filename = ""
                st.session_state.current_pdf_summary = ""
                st.rerun()
    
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
            if st.button("✨ Summarize PDF", key="pdf_btn"):
                with st.spinner("Summarizing PDF with AI..."):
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
                            st.markdown("### Summary")
                            st.write(data["summary"])
                            # Add to history
                            st.session_state.history.insert(0, {
                                'type': 'pdf',
                                'input': f"{st.session_state.current_pdf_filename} ({len(st.session_state.extracted_pdf_text):,} chars)",
                                'summary': data["summary"],
                                'timestamp': st.session_state.get('timestamp', '')
                            })
                        else:
                            st.error("❌ An error occurred during summarization. Please try again.")
                    except Exception as e:
                        st.error(f"❌ Connection error: {str(e)}")
    
    # Load saved summary
    if st.session_state.current_pdf_summary:
        st.markdown("### Saved Summary")
        st.write(st.session_state.current_pdf_summary)

with tab3:
    st.markdown("### View and restore your past summaries")
    
    # Display history
    if not st.session_state.history:
        st.info("No history yet. Start summarizing to see your past results here.")
    else:
        for idx, item in enumerate(st.session_state.history[:20]):  # Limit to 20
            with st.container():
                col1, col2 = st.columns([1, 4])
                with col1:
                    icon = "📝" if item['type'] == 'text' else "📄"
                    st.markdown(f"**{icon} {item['type'].upper()}**")
                with col2:
                    st.markdown(f"**Input:** {item['input']}")
                    st.markdown(f"**Summary:** {item['summary'][:200]}...")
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

with tab4:
    st.markdown("### Customize your experience")
    
    # Settings checkboxes
    dark_mode = st.checkbox("Dark Mode", value=True, key="dark_mode")
    auto_save = st.checkbox("Auto-Save History", value=True, key="auto_save")
    notifications = st.checkbox("Enable Notifications", value=False, key="notifications")
    
    if st.button("💾 Save Settings"):
        st.success("Settings saved!")
        # Here you can persist via session state or local storage if needed

with tab5:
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
