
from pathlib import Path
from threading import Lock
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from src.extract import extract_pdf
from src.clean import clean_data
from src.chunk import create_chunks
from src.index import create_index
from src.retrieve import load_vector_db
from src.pipeline import ask_question

app = FastAPI(title="Simple PDF RAG")

pipeline_lock = Lock()

class QuestionRequest(BaseModel):
    question: str
    evaluate: bool = False

@app.get("/")
def home():
    return {"message": "RAG API is running"}

@app.post("/upload")
def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")

    content = file.file.read(20 * 1024 * 1024 + 1)

    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(400, "Maximum file size is 20 MB.")

    if not content.startswith(b"%PDF-"):
        raise HTTPException(400, "Invalid PDF file.")

    with pipeline_lock:

        Path("data").mkdir(exist_ok=True)

        path = Path("data/document.pdf")
        path.write_bytes(content)

        try:
            pages = extract_pdf(str(path))
            clean_data()
            chunks = create_chunks()
            create_index()

            load_vector_db.cache_clear()

        except Exception:
            raise HTTPException(
                422, "Document processing failed."
            )

        return {
            "status": "success",
            "filename": file.filename,
            "pages": len(pages),
            "chunks": len(chunks)
        }

@app.post("/ask")
def ask(request: QuestionRequest):

    with pipeline_lock:

        if not Path("vector_store/index.faiss").exists():
            raise HTTPException(400, "Upload a PDF first.")

        return ask_question(
            request.question,
            request.evaluate
        )