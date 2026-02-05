# agents/file_parser.py
import fitz  # PyMuPDF

def convert_pdf_to_markdown(file_path: str) -> str:
    """
    Converts a PDF file to high-quality Markdown text using PyMuPDF.
    """
    try:
        with fitz.open(file_path) as doc:
            markdown_text = ""
            for page in doc:
                # The 'markdown' option is powerful and preserves structure
                markdown_text += page.get_text("markdown")
        return markdown_text
    except Exception as e:
        # Handle potential errors with file reading
        raise ValueError(f"Failed to convert PDF to Markdown: {e}")