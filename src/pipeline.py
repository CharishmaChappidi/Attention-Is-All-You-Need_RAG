
import time
from src.guardrails import validate_query, validate_output
from src.retrieve import retrieve
from src.generate import generate_answer
from src.evaluate import judge_answer


def ask_question(question, evaluate=False):

    start = time.perf_counter()

    # 1. Input guardrails
    allowed, cleaned_question = validate_query(question)

    if not allowed:
        return {
            "status": "blocked",
            "answer": cleaned_question,
            "sources": []
        }

    # 2. Retrieval and reranking
    retrieval_start = time.perf_counter()

    documents = retrieve(cleaned_question, top_k=3)

    retrieval_time = time.perf_counter() - retrieval_start

    # 3. Generation
    answer = generate_answer(
        cleaned_question,
        documents
    )

    # 4. Output guardrails
    answer = validate_output(answer)

    # 5. Optional LLM evaluation
    evaluation = None

    if evaluate and documents:

        evaluation = judge_answer(
            cleaned_question,
            answer,
            documents
        )

        if (
            evaluation["overall_score"] < 0.75
            or float(evaluation["faithfulness"]) < 0.75
        ):
            answer = (
                "I could not verify a sufficiently reliable "
                "answer from the document."
            )

    # 6. Source citations
    sources = [
        {
            "source_id": i + 1,
            "document": doc.metadata["source"],
            "page": doc.metadata["page"],
            "chunk_id": doc.metadata["chunk_id"]
        }
        for i, doc in enumerate(documents)
    ]

    return {
        "status": "success",
        "answer": answer,
        "sources": sources,
        "evaluation": evaluation,
        "retrieval_time": round(retrieval_time, 3),
        "response_time": round(
            time.perf_counter() - start, 3
        )
    }


if __name__ == "__main__":

    while True:

        question = input("\nAsk a question: ")

        if question.lower() == "exit":
            break

        result = ask_question(question)

        print("\nAnswer:", result["answer"])
        print("Sources:", result["sources"])
