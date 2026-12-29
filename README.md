# Simple PDF RAG Application

An end-to-end Retrieval-Augmented Generation (RAG) application that enables users to upload PDF documents and ask context-aware questions with source citations.

## Features

- PDF text, image and table extraction
- Data cleaning and JSON storage
- Recursive text chunking
- Hugging Face embeddings
- FAISS vector indexing
- Semantic retrieval and reranking
- Input and output guardrails
- PII masking
- LLM-based answer generation
- Source citations
- LLM as a judge
- Response latency monitoring
- Interactive Streamlit dashboard
- FastAPI backend
- Pytest unit testing
- Docker deployment

## Technology Stack

Python, PyMuPDF, pdfplumber, LangChain, Hugging Face, FAISS, OpenAI, FastAPI, Streamlit, Pytest and Docker.

## Architecture

PDF Upload → Extraction → Cleaning → JSON → Chunking → Embeddings → FAISS → Retrieval → Reranking → LLM → Guardrails → Answer with Citations

## Installation

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and configure your OpenAI API key.

## Run the RAG Pipeline

Place your PDF at `data/document.pdf`.

```bash
python -m src.extract
python -m src.clean
python -m src.chunk
python -m src.index
python -m src.pipeline
```

## Run the Backend

```bash
uvicorn main:app --reload
```

API documentation: http://localhost:8000/docs

## Run the Frontend

```bash
streamlit run app.py
```

Dashboard: http://localhost:8501

## Testing

```bash
python -m pytest tests/ -v
```

## Docker Deployment

```bash
docker compose up --build
```

## Current Scope

The application supports single-document, text-based PDF question answering. Image understanding and comprehensive table retrieval are planned enhancements.

## Author

Charishma Chappidi