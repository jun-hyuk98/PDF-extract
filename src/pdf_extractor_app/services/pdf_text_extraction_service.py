"""PDF text extraction service."""

from __future__ import annotations


class PdfTextExtractionService:
    """Extract full text from a PDF using pdfplumber."""

    def extract_text(self, pdf_path: str) -> str:
        """Extract concatenated page text from the provided PDF path."""
        import pdfplumber

        pages: list[str] = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                pages.append(page.extract_text() or "")
        return "\n".join(pages)
