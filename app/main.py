
from pathlib import Path

from app.pdf_extractor import extract_pdf
from app.chunker import chunk_document
from app.chroma_ingestor import ingest_chunks


def run_ingestion():

    project_root = Path(__file__).resolve().parent.parent

    pdf_path = project_root / "data" / "employee_handbook.pdf"

    # 1. Extraccion
    extracted_document = extract_pdf(str(pdf_path))

    print("Documento extraido correctamente.")

    # 2. Chunking
    chunks = chunk_document(
        extracted_document,
        max_words=350,
        overlap_words=50
    )

    print(f"Chunks generados: {len(chunks)}")

    # 3. Politica de privacidad + ChromaDB
    result = ingest_chunks(chunks)

    print("\nResultado de la ingesta:")
    print(result)

    return result

if __name__ == "__main__":
    run_ingestion()