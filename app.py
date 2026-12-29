
import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Document Intelligence",
    layout="wide"
)

st.title("Document Intelligence")
st.caption("PDF Question Answering using RAG")

uploaded_file = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)

if uploaded_file and st.button("Process Document"):

    with st.spinner("Extracting and indexing document..."):

        try:
            response = requests.post(
                f"{API_URL}/upload",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                },
                timeout=600
            )

            response.raise_for_status()

            st.session_state["document"] = response.json()
            st.success("Document processed successfully.")

        except requests.RequestException as error:
            st.error(f"Processing failed: {error}")

if "document" in st.session_state:

    data = st.session_state["document"]

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Pages", data.get("pages", 0))
    col2.metric("Total Chunks", data.get("chunks", 0))
    col3.metric("Index Status", "Ready")

    st.divider()

    st.subheader("Ask your document")

    question = st.text_input("Enter your question")

    evaluate = st.checkbox("Enable LLM evaluation")

    if st.button("Generate Answer") and question.strip():

        with st.spinner("Retrieving and generating answer..."):

            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={
                        "question": question,
                        "evaluate": evaluate
                    },
                    timeout=600
                )

                response.raise_for_status()

                result = response.json()

                st.subheader("Answer")
                st.write(result.get("answer", "No answer returned."))

                if result.get("sources"):

                    st.subheader("Sources")
                    st.dataframe(result["sources"])

                if "response_time" in result:

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Retrieval Time",
                        f"{result['retrieval_time']} s"
                    )

                    col2.metric(
                        "Response Time",
                        f"{result['response_time']} s"
                    )

                if result.get("evaluation"):

                    st.subheader("Evaluation")
                    st.json(result["evaluation"])

            except requests.RequestException as error:
                st.error(f"Request failed: {error}")