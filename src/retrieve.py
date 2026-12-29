
from functools import lru_cache
from langchain_community.vectorstores import FAISS
from sentence_transformers import CrossEncoder
from src.index import get_embeddings


@lru_cache(maxsize=1)
def load_vector_db():

    return FAISS.load_local(
        "vector_store",
        get_embeddings(),
        allow_dangerous_deserialization=True
    )


@lru_cache(maxsize=1)
def load_reranker():

    return CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )


def retrieve(question, top_k=3, page=None):

    vector_db = load_vector_db()

    # Optional metadata filtering
    metadata_filter = None

    if page is not None:
        metadata_filter = {"page": page}

    # Retrieve initial candidates
    documents = vector_db.similarity_search(
        question,
        k=10,
        filter=metadata_filter,
        fetch_k=50
    )

    if not documents:
        return []

    # Rerank retrieved chunks
    pairs = [
        [question, doc.page_content]
        for doc in documents
    ]

    scores = load_reranker().predict(pairs)

    ranked = sorted(
        zip(documents, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return [
        doc for doc, score in ranked[:top_k]
    ]
