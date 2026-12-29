
import json
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks():

    data = json.loads(
        Path("processed/cleaned_text.json")
        .read_text(encoding="utf-8")
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for record in data:

        page_chunks = splitter.split_text(record["text"])

        for text in page_chunks:

            chunks.append({
                "chunk_id": len(chunks) + 1,
                "source": record["source"],
                "page": record["page"],
                "text": text
            })

    Path("processed/chunks.json").write_text(
        json.dumps(chunks, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Total chunks:", len(chunks))

    return chunks


if __name__ == "__main__":
    create_chunks()
