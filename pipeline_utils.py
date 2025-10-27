# pipeline_utils.py
from drive_utils import extract_text_auto
from langchain_core.documents import Document
from rag_pipeline import create_vector_store_from_documents
from rag_pipeline import create_rag_chain


def process_multiple_drive_files(service, files):
    documents = []
    for f in files:
        try:
            text = extract_text_auto(service, f)
            if text and text.strip():
                documents.append(
                    Document(page_content=text, metadata={"source": f["name"]})
                )
        except Exception as e:
            print(f"⚠️ Skipping {f['name']} due to error: {e}")

    if not documents:
        raise ValueError("No readable documents found in selected folder.")

    vectordb = create_vector_store_from_documents(documents)
    rag_chain = create_rag_chain(vectordb)
    # return chain and number of files indexed
    return rag_chain, len(documents)
