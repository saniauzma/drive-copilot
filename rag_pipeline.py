import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set")


def create_vector_store(text: str, source: str = "combined"):
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=120)
    chunks = splitter.split_text(text)
    print("✅ Total split docs:", len(chunks))

    documents = [
        Document(page_content=chunk, metadata={"source": source, "chunk_id": i})
        for i, chunk in enumerate(chunks)
    ]
    embeddings = OpenAIEmbeddings(api_key=OPENAI_API_KEY)
    vectordb = Chroma.from_documents(documents=documents, embedding=embeddings)
    return vectordb


def create_vector_store_from_documents(documents: list[Document]):
    """
    documents: list of Document(page_content=..., metadata={"source": filename})
    Use split_documents so metadata (source) is preserved on chunks.
    """
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=120)
    # split_docs = splitter.split_documents(documents)  # preserves metadata
    split_docs = []
    for doc in documents:
        splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=150)
        for chunk in splitter.split_text(doc.page_content):
            split_docs.append(
                Document(
                    page_content=f"{doc.metadata['source']} — {chunk}",
                    metadata=doc.metadata,
                )
            )

    print("✅ Total split docs:", len(split_docs))

    embeddings = OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))
    vectordb = Chroma.from_documents(documents=split_docs, embedding=embeddings)
    return vectordb


def create_rag_chain(vectordb):
    # retriever = vectordb.as_retriever(search_type="similarity", search_kwargs={"k": 8})
    retriever = vectordb.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 12, "lambda_mult": 0.3},
    )

    llm = ChatOpenAI(
        model="gpt-4o-mini", temperature=0, openai_api_key=os.getenv("OPENAI_API_KEY")
    )

    prompt = ChatPromptTemplate.from_template(
        """
        You are an intelligent assistant.
        Use the context below to answer the question as accurately as possible.
        If the context does not directly answer, reason logically from the context
        without making up facts.
        Always provide an answer using available information.

        Context:
        {context}

        Format:
        Answer: <your answer here>
        Sources: <comma-separated filenames>

        Question: {question}

        Answer:
        """
    )

    def format_docs_with_source(docs):
        """Prepare combined text and collect file names for citations."""
        joined_text = "\n\n".join([doc.page_content for doc in docs])
        sources = list(
            {doc.metadata.get("source") for doc in docs if doc.metadata.get("source")}
        )
        return {"context": joined_text, "sources": sources}

    def get_context(inputs):
        question = inputs["question"]
        docs = retriever.invoke(question)
        ctx = format_docs_with_source(docs)
        print(f"🔍 Retrieved docs for question: {question}")
        for d in docs:
            print(f"  • source={d.metadata.get('source')}  | len={len(d.page_content)}")
        return ctx

    rag_chain = (
        {
            "context": lambda x: get_context(x)["context"],
            "question": lambda x: x["question"],
            "sources": lambda x: get_context(x)["sources"],
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain
