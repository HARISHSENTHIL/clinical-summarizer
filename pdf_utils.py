import io
import pypdf

def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text from uploaded PDF file using pypdf."""
    try:
        pdf_reader = pypdf.PdfReader(io.BytesIO(uploaded_file.read()))
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    
    except Exception as e:
        return f"Error extracting PDF text: {str(e)}"