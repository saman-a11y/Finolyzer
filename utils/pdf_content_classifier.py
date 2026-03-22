import fitz  # PyMuPDF
import re

def normalize_text(text: str) -> str:
    """
    Normalizes extracted PDF text.
    - lowercase
    - remove line breaks
    - remove ordinal suffixes (1st, 2nd, 3rd, 4th, etc.)
    """
    if not text:
        return ""
        
    # Lowercase
    text = text.lower()
    
    # Remove line breaks and multiple spaces
    text = re.sub(r'\s+', ' ', text)
    
    # Remove ordinal suffixes: 1st, 2nd, 3rd, 4th, 21st, 22nd, etc.
    # But only if attached to a number.
    text = re.sub(r'(\d+)(st|nd|rd|th)\b', r'\1', text)
    
    return text.strip()

def extract_pdf_content(file_path: str, pages: int = 3) -> str:
    """
    Extracts the text from the first N pages of a PDF using PyMuPDF.
    """
    text_content = ""
    try:
         with fitz.open(file_path) as doc:
             # Limit to the min of requested pages or total pages
             num_pages = min(pages, len(doc))
             for i in range(num_pages):
                 page = doc[i]
                 page_text = page.get_text("text")
                 if page_text:
                     text_content += page_text + " "
                     
         return normalize_text(text_content)
    except Exception as e:
         print(f"Failed to extract content from {file_path}: {e}")
         return ""
