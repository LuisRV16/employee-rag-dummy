
from pathlib import Path
import fitz


def extract_pdf(pdf_path: str) -> dict:
    """
    Extrae texto y metadatos de un documento PDF.

    Returns:
        dict:
            - document_name
            - metadata
            - pages
    """

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(
            f"No se encontró el documento: {pdf_path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError("El archivo debe ser PDF.")

    pages = []

    with fitz.open(path) as document:

        if document.is_encrypted:
            raise ValueError(
                "El documento está protegido con contraseña."
            )

        metadata = document.metadata or {}

        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text", sort=True)

            pages.append({
                "page_number": page_number,
                "text": text.strip()
            })

        extracted_document = {
            "document_name": path.name,
            "metadata": {
                "title": metadata.get("title"),
                "author": metadata.get("author"),
                "subject": metadata.get("subject"),
                "creation_date": metadata.get("creationDate"),
                "page_count": len(document)
            },
            "pages": pages
        }

    return extracted_document
