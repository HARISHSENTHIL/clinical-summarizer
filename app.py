import streamlit as st
import json
import os
from dotenv import load_dotenv
from extractor import ClinicalExtractor
from pdf_utils import extract_text_from_pdf

load_dotenv()

# Page config
st.set_page_config(
    page_title="Clinical Summarizer",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Dark Mode CSS - Complete styling for all components
st.markdown("""
<style>
    /* Main app background */
    .stApp {
        background-color: #0f1117;
        color: #fafafa;
    }
    
    /* Header styling */
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #ffffff;
        text-align: center;
        padding: 1.5rem 0;
        border-bottom: 3px solid #3b82f6;
        margin-bottom: 0.5rem;
        background: linear-gradient(90deg, #1e3a5f 0%, #0f1117 50%, #1e3a5f 100%);
        border-radius: 8px;
    }
    
    .sub-header {
        font-size: 1rem;
        color: #9ca3af;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* Section titles */
    .section-title {
        font-size: 1.15rem;
        font-weight: 600;
        color: #ffffff;
        padding: 0.75rem 1rem;
        border-left: 4px solid #3b82f6;
        margin: 1.5rem 0 1rem 0;
        background-color: #1e293b;
        border-radius: 0 8px 8px 0;
    }
    
    /* Tags styling */
    .symptom-tag {
        display: inline-block;
        background: #78350f;
        color: #fef3c7;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        margin: 0.3rem;
        font-weight: 500;
        border: 1px solid #a16207;
    }
    
    .risk-tag {
        display: inline-block;
        background: #7f1d1d;
        color: #fecaca;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        margin: 0.3rem;
        font-weight: 500;
        border: 1px solid #b91c1c;
    }
    
    .test-tag {
        display: inline-block;
        background: #1e3a8a;
        color: #bfdbfe;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        margin: 0.3rem;
        font-weight: 500;
        border: 1px solid #2563eb;
    }
    
    .family-tag {
        display: inline-block;
        background: #581c87;
        color: #e9d5ff;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        margin: 0.3rem;
        font-weight: 500;
        border: 1px solid #7c3aed;
    }
    
    /* Summary box */
    .summary-box {
        background: linear-gradient(135deg, #1e3a5f 0%, #0f172a 100%);
        color: #e2e8f0;
        padding: 1.5rem;
        border-radius: 12px;
        line-height: 1.8;
        font-size: 1rem;
        border: 1px solid #334155;
        margin-top: 1rem;
    }
    
    /* Info box for social history */
    .info-box {
        background-color: #1e293b;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border: 1px solid #334155;
    }
    
    .info-item {
        color: #e2e8f0;
        padding: 0.3rem 0;
        font-size: 0.95rem;
    }
    
    /* Force all text to be visible */
    .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li {
        color: #e2e8f0 !important;
    }
    
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
    }
    
    /* Radio buttons */
    .stRadio > label {
        color: #e2e8f0 !important;
    }
    .stRadio > div {
        background-color: transparent;
    }
    .stRadio > div > label {
        color: #e2e8f0 !important;
    }
    .stRadio > div > label > div {
        color: #e2e8f0 !important;
    }
    div[data-testid="stRadio"] label {
        color: #e2e8f0 !important;
    }
    div[data-testid="stRadio"] p {
        color: #e2e8f0 !important;
    }
    
    /* Text area */
    .stTextArea > label {
        color: #e2e8f0 !important;
    }
    .stTextArea textarea {
        background-color: #1e293b !important;
        color: #e2e8f0 !important;
        border: 1px solid #475569 !important;
        border-radius: 8px;
    }
    .stTextArea textarea::placeholder {
        color: #64748b !important;
    }
    div[data-testid="stTextArea"] label {
        color: #e2e8f0 !important;
    }
    
    /* File uploader */
    .stFileUploader > label {
        color: #e2e8f0 !important;
    }
    div[data-testid="stFileUploader"] label {
        color: #e2e8f0 !important;
    }
    div[data-testid="stFileUploader"] section {
        background-color: #1e293b !important;
        border: 2px dashed #475569 !important;
        border-radius: 8px;
    }
    div[data-testid="stFileUploader"] section > div {
        color: #e2e8f0 !important;
    }
    div[data-testid="stFileUploader"] small {
        color: #9ca3af !important;
    }
    div[data-testid="stFileUploader"] button {
        background-color: #3b82f6 !important;
        color: white !important;
    }
    
    /* Primary button */
    .stButton > button {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
        color: white !important;
        font-weight: 600;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        width: 100%;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
    }
    .stButton > button:disabled {
        background: #374151 !important;
        color: #6b7280 !important;
    }
    
    /* Download buttons */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        color: white !important;
        font-weight: 600;
        border: none;
        border-radius: 8px;
    }
    .stDownloadButton > button:hover {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1e293b !important;
        color: #e2e8f0 !important;
        border-radius: 8px;
    }
    .streamlit-expanderContent {
        background-color: #1e293b !important;
        color: #e2e8f0 !important;
    }
    div[data-testid="stExpander"] {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
        border-radius: 8px;
    }
    div[data-testid="stExpander"] summary {
        color: #e2e8f0 !important;
    }
    div[data-testid="stExpander"] div[data-testid="stMarkdownContainer"] {
        color: #e2e8f0 !important;
    }
    
    /* Divider */
    hr {
        border-color: #334155 !important;
    }
    
    /* Spinner */
    .stSpinner > div {
        color: #3b82f6 !important;
    }
    
    /* Warning/Error/Success messages */
    div[data-testid="stAlert"] {
        background-color: #1e293b !important;
        color: #e2e8f0 !important;
    }
    .stAlert {
        background-color: #1e293b !important;
        color: #e2e8f0 !important;
    }
    
    /* Caption text */
    .stCaption, small {
        color: #9ca3af !important;
    }
    
    /* Columns gap */
    .block-container {
        padding-top: 2rem;
    }
    
    /* Placeholder text */
    .placeholder-box {
        background-color: #1e293b;
        border: 2px dashed #475569;
        border-radius: 12px;
        padding: 3rem;
        text-align: center;
        color: #64748b;
        margin-top: 1rem;
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #1e293b;
    }
    ::-webkit-scrollbar-thumb {
        background: #475569;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #64748b;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🏥 Clinical Summarizer</h1>', unsafe_allow_html=True)

@st.cache_resource
def get_extractor():
    return ClinicalExtractor()

try:
    extractor = get_extractor()
    extractor_available = True
except Exception as e:
    extractor_available = False
    st.error(f"⚠️ Extractor initialization failed: {str(e)}. Please check your API key in .env file.")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<div class="section-title">Input Transcript</div>', unsafe_allow_html=True)
    
    input_method = st.radio(
        "Choose input method:",
        ["Paste Text", "Upload File"],
        horizontal=True,
        label_visibility="visible"
    )
    
    transcript = ""
    
    if input_method == "Paste Text":
        transcript = st.text_area(
            "Paste consultation transcript:",
            height=400,
            placeholder="Paste the doctor-patient conversation here...",
            label_visibility="visible"
        )
    else:
        uploaded_file = st.file_uploader(
            "Upload file (TXT or PDF)",
            type=["txt", "pdf"],
            label_visibility="visible"
        )
        if uploaded_file:
            if uploaded_file.name.endswith(".pdf"):
                transcript = extract_text_from_pdf(uploaded_file)
            else:
                transcript = uploaded_file.read().decode("utf-8")
            
            with st.expander("Preview uploaded content", expanded=False):
                st.text(transcript[:2000] + "..." if len(transcript) > 2000 else transcript)
    
    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("Analyze Transcript", use_container_width=True, disabled=not extractor_available)

with col2:
    st.markdown('<div class="section-title">Extracted Information</div>', unsafe_allow_html=True)
    
    if analyze_btn and transcript and extractor_available:
        with st.spinner("Analyzing transcript..."):
            result = extractor.extract(transcript)
            
            if "error" in result:
                st.error(f" Error: {result['error']}")
            else:
                st.session_state.result = result
    
    if "result" in st.session_state:
        result = st.session_state.result
        
        st.markdown("#### 🩺 Symptoms")
        if result.get("symptoms"):
            for sym in result["symptoms"]:
                sym_text = sym.get("name", "Unknown")
                if sym.get("duration"):
                    sym_text += f" ({sym['duration']})"
                st.markdown(f'<span class="symptom-tag">{sym_text}</span>', unsafe_allow_html=True)
                
                details = []
                if sym.get("triggers"):
                    details.append(f"**Triggers:** {', '.join(sym['triggers'])}")
                if sym.get("relieving_factors"):
                    details.append(f"**Relieved by:** {', '.join(sym['relieving_factors'])}")
                if sym.get("associated_symptoms"):
                    details.append(f"**Associated:** {', '.join(sym['associated_symptoms'])}")
                if details:
                    st.caption(" | ".join(details))
        else:
            st.markdown("*No symptoms identified*")
        
        st.divider()
        
        st.markdown("#### 👨‍👩‍👧 Family History")
        if result.get("family_history"):
            for fh in result["family_history"]:
                relation = fh.get("relation", "Unknown").capitalize()
                condition = fh.get("condition", "Unknown")
                st.markdown(f'<span class="family-tag">{relation}: {condition}</span>', unsafe_allow_html=True)
        else:
            st.markdown("*No family history mentioned*")
        
        st.divider()
        
        st.markdown("#### 🏃 Social History")
        social = result.get("social_history", {})
        if social:
            st.markdown(f"""
            <div class="info-box">
                <div class="info-item">🚬 <strong>Smoking:</strong> {social.get('smoking', 'Not mentioned')}</div>
                <div class="info-item">🍺 <strong>Alcohol:</strong> {social.get('alcohol', 'Not mentioned')}</div>
                <div class="info-item">☕ <strong>Caffeine:</strong> {social.get('caffeine', 'Not mentioned')}</div>
                <div class="info-item">😴 <strong>Sleep:</strong> {social.get('sleep', 'Not mentioned')}</div>
                <div class="info-item">😰 <strong>Stress:</strong> {social.get('stress', 'Not mentioned')}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("*No social history mentioned*")
        
        st.divider()
        
        st.markdown("#### ⚠️ Risk Factors")
        if result.get("risk_factors"):
            for rf in result["risk_factors"]:
                st.markdown(f'<span class="risk-tag">{rf}</span>', unsafe_allow_html=True)
        else:
            st.markdown("*No risk factors identified*")
        
        st.divider()
        
        st.markdown("#### 🧪 Recommended Tests")
        if result.get("recommended_tests"):
            for test in result["recommended_tests"]:
                st.markdown(f'<span class="test-tag">{test}</span>', unsafe_allow_html=True)
        else:
            st.markdown("*No tests recommended*")
        
        st.markdown('<div class="section-title">📋 Clinical Summary</div>', unsafe_allow_html=True)
        summary = result.get("clinical_summary", "No summary generated")
        st.markdown(f'<div class="summary-box">{summary}</div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### 📥 Download Results")
        col_dl1, col_dl2 = st.columns(2)
        
        with col_dl1:
            json_str = json.dumps(result, indent=2)
            st.download_button(
                label="📄 Download JSON",
                data=json_str,
                file_name="clinical_extraction.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col_dl2:
            symptoms_text = '\n'.join([
                f"  • {s['name']} - Duration: {s.get('duration', 'N/A')}, Triggers: {', '.join(s.get('triggers', ['N/A']))}"
                for s in result.get('symptoms', [])
            ]) or '  None identified'
            
            family_text = '\n'.join([
                f"  • {fh.get('relation', 'Unknown').capitalize()}: {fh.get('condition', 'Unknown')}"
                for fh in result.get('family_history', [])
            ]) or '  None mentioned'
            
            risk_text = '\n'.join([f"  • {rf}" for rf in result.get('risk_factors', [])]) or '  None identified'
            test_text = '\n'.join([f"  • {t}" for t in result.get('recommended_tests', [])]) or '  None recommended'
            
            social_hist = result.get('social_history', {})
            
            report = f"""CLINICAL EXTRACTION REPORT
{'='*60}

SYMPTOMS:
{symptoms_text}

FAMILY HISTORY:
{family_text}

SOCIAL HISTORY:
  • Smoking: {social_hist.get('smoking', 'Not mentioned')}
  • Alcohol: {social_hist.get('alcohol', 'Not mentioned')}
  • Caffeine: {social_hist.get('caffeine', 'Not mentioned')}
  • Sleep: {social_hist.get('sleep', 'Not mentioned')}
  • Stress: {social_hist.get('stress', 'Not mentioned')}

RISK FACTORS:
{risk_text}

RECOMMENDED TESTS:
{test_text}

CLINICAL SUMMARY:
{result.get('clinical_summary', 'No summary generated')}

{'='*60}
Generated by Clinical Summarizer
"""
            st.download_button(
                label="📝 Download Report",
                data=report,
                file_name="clinical_report.txt",
                mime="text/plain",
                use_container_width=True
            )

    elif analyze_btn and not transcript:
        st.warning("⚠️ Please provide a transcript to analyze.")
    
    elif "result" not in st.session_state:
        st.markdown("""
        <div class="placeholder-box">
            <p style="font-size: 3rem; margin-bottom: 1rem;">📋</p>
            <p style="font-size: 1.1rem; color: #9ca3af;">Upload or paste a transcript and click <strong style="color: #e2e8f0;">Analyze</strong> to extract clinical information</p>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)
st.divider()
st.markdown(
    '<p style="text-align:center; color:#64748b; font-size:0.85rem; padding: 1rem 0;">'
    '🏥 Built for clinical documentation assistance</p>',
    unsafe_allow_html=True
)
