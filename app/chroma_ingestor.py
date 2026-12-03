
import json
import hashlib

from pathlib import Path

import chromadb

from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)

from app.ingestion_policy import evaluate_ingestion_chunk


# --------------------------------------------------
# CONFIGURACION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CHROMA_PATH = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "employee_handbook"

MODEL_NAME = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)


# --------------------------------------------------
# INICIALIZACION DE CHROMADB
# --------------------------------------------------

def initialize_collection():

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    embedding_function = SentenceTransformerEmbeddingFunction(
        model_name=MODEL_NAME
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_function,
        metadata={
            "hnsw:space": "cosine"
        }
    )

    return collection


# --------------------------------------------------
# IDENTIFICADOR DETERMINISTA
# --------------------------------------------------

def generate_chunk_id(chunk: dict) -> str:

    content = (
        chunk["metadata"]["document_name"]
        + ":"
        + str(chunk["metadata"]["chunk_index"])
        + ":"
        + chunk["text"]
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# PREPARACION DE METADATOS
# --------------------------------------------------

def prepare_metadata(metadata: dict) -> dict:

    prepared = {}

    for key, value in metadata.items():

        if value is None:
            continue

        if isinstance(value, (str, int, float, bool)):
            prepared[key] = value

        elif isinstance(value, (list, dict)):
            prepared[key] = json.dumps(
                value,
                ensure_ascii=False
            )

        else:
            prepared[key] = str(value)

    return prepared


# --------------------------------------------------
# INGESTA DE CHUNKS
# --------------------------------------------------

def ingest_chunks(chunks: list[dict]) -> dict:

    collection = initialize_collection()

    ids = []
    documents = []
    metadatas = []

    rejected = 0

    for chunk in chunks:

        # Evaluacion de privacidad
        policy_result = evaluate_ingestion_chunk(
            chunk["text"],
            metadata=chunk["metadata"]
        )

        # Descartar contenido no autorizado
        if not policy_result.allowed:
            rejected += 1
            continue

        # Utilizar exclusivamente el texto sanitizado
        sanitized_text = policy_result.sanitized_text

        if not sanitized_text or not sanitized_text.strip():
            rejected += 1
            continue

        # Conservar metadatos del documento y de la politica
        final_metadata = {
            **chunk["metadata"],
            **policy_result.metadata
        }

        chunk_id = generate_chunk_id(chunk)

        ids.append(chunk_id)
        documents.append(sanitized_text)
        metadatas.append(
            prepare_metadata(final_metadata)
        )

    # Insertar o actualizar los chunks autorizados
    if ids:

        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )

    return {
        "total_chunks": len(chunks),
        "stored_chunks": len(ids),
        "rejected_chunks": rejected,
        "collection": COLLECTION_NAME
    }
