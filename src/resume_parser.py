"""Extract text from PDF resumes using PyMuPDF."""
from pathlib import Path
import pymupdf  # PyMuPDF

MAX_FILE_SIZE_MB = 10

def extract_resume_text(pdf_path: str) -> str:
    """Validate a PDF and return its extracted text."""
    path = Path(pdf_path).expanduser()

    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Resume file not found: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError("Please provide a PDF file.")
    if path.stat().st_size > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise ValueError(f"PDF must be smaller than {MAX_FILE_SIZE_MB} MB.")

    try:
        with pymupdf.open(path) as document:
            if not document.is_pdf:
                raise ValueError("The file content is not PDF.")
            if document.is_encrypted:
                raise ValueError("Encrypted PDFs are not supported.")
            text = "\n".join(page.get_text("text", sort=True) for page in document)
    except pymupdf.FileDataError as exc:
        raise ValueError("The file is not a valid readable PDF.") from exc

    text = text.strip()
    if not text:
        raise ValueError(
            "No text could be extracted. This may be a scanned PDF; OCR can be added later."
        )
    return text
