
import json
from pathlib import Path
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


def get_embeddings():

    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        encode_kwargs={"normalize_embeddings": True}
    )


def create_index():

    chunks = json.loads(
        Path("processed/chunks.json")
        .read_text(encoding="utf-8")
    )

    documents = [
        Document(
            page_content=chunk["text"],
            metadata={
                "source": chunk["source"],
                "page": chunk["page"],
                "chunk_id": chunk["chunk_id"]
            }
        )
        for chunk in chunks
    ]

    vector_db = FAISS.from_documents(
        documents,
        get_embeddings()
    )

    vector_db.save_local("vector_store")

    print("Vector index created successfully.")
    print("Total vectors:", vector_db.index.ntotal)

    return vector_db


if __name__ == "__main__":
    create_index()
