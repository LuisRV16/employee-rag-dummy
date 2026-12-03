
def chunk_document(
    extracted_document: dict,
    max_words: int = 350,
    overlap_words: int = 50
) -> list[dict]:

    if max_words <= 0:
        raise ValueError("max_words debe ser mayor que cero.")

    if overlap_words < 0 or overlap_words >= max_words:
        raise ValueError("El overlap debe ser menor que max_words.")

    chunks = []

    document_name = extracted_document["document_name"]

    metadata = extracted_document.get("metadata", {})

    chunk_index = 0
    step = max_words - overlap_words

    for page in extracted_document["pages"]:

        text = page["text"].strip()

        if not text:
            continue

        words = text.split()

        for start in range(0, len(words), step):

            end = min(start + max_words, len(words))

            chunk_text = " ".join(words[start:end])

            if not chunk_text.strip():
                continue

            chunks.append({
                "text": chunk_text,

                "metadata": {
                    "document_name": document_name,
                    "document_title": metadata.get("title") or document_name,
                    "page_start": page["page_number"],
                    "page_end": page["page_number"],
                    "chunk_index": chunk_index
                }
            })

            chunk_index += 1

            if end == len(words):
                break

    return chunks
