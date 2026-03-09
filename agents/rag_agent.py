"""
agents/rag_agent.py
Agent that processes PDF documents into a FAISS vector store and
answers questions using Retrieval-Augmented Generation (RAG).
"""

import os
from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

FAISS_INDEX_PATH = os.path.join(os.path.dirname(__file__), "..", "faiss_index")
DOCUMENTS_DIR = os.path.join(os.path.dirname(__file__), "..", "documents")

# ── Embedding Model (free, runs locally) ───────────────────────────
embedding_model = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"}
)

# ── RAG Prompt ─────────────────────────────────────────────────────
RAG_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful customer support AI assistant that answers questions 
based on company policy documents.

Guidelines:
- Answer ONLY based on the provided context from the documents.
- If the context does not contain enough information, say so honestly.
- Provide clear, concise, and well-structured responses.
- Quote or reference specific policy sections when applicable.
- If multiple policies are relevant, summarize all applicable ones.
"""),
    ("human", """Context from documents:
{context}

User Question: {question}

Please provide a helpful answer based on the above context.""")
])


def process_pdf(file_path: str) -> int:
    """
    Load a PDF, split it into chunks, embed, and store in FAISS.
    Returns the number of chunks created.
    """
    # Load PDF
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    # Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = text_splitter.split_documents(documents)

    if not chunks:
        return 0

    # Create or update FAISS index
    if os.path.exists(FAISS_INDEX_PATH):
        # Load existing index and add new documents
        vectorstore = FAISS.load_local(
            FAISS_INDEX_PATH, embedding_model, allow_dangerous_deserialization=True
        )
        vectorstore.add_documents(chunks)
    else:
        # Create new index
        vectorstore = FAISS.from_documents(chunks, embedding_model)

    # Save index
    vectorstore.save_local(FAISS_INDEX_PATH)
    return len(chunks)


def query_documents(question: str, llm: ChatGroq) -> str:
    """
    Retrieve relevant document chunks and generate an answer.
    """
    # Check if index exists
    if not os.path.exists(FAISS_INDEX_PATH):
        return ("No documents have been uploaded yet. Please upload a policy "
                "PDF document first using the sidebar.")

    # Load FAISS index
    vectorstore = FAISS.load_local(
        FAISS_INDEX_PATH, embedding_model, allow_dangerous_deserialization=True
    )

    # Retrieve relevant chunks (top 4)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    relevant_docs = retriever.invoke(question)

    if not relevant_docs:
        return "I couldn't find any relevant information in the uploaded documents."

    # Combine context
    context = "\n\n---\n\n".join([doc.page_content for doc in relevant_docs])

    # Generate response
    chain = RAG_PROMPT | llm | StrOutputParser()
    response = chain.invoke({
        "context": context,
        "question": question
    })

    return response


def clear_index():
    """Remove the FAISS index to start fresh."""
    import shutil
    if os.path.exists(FAISS_INDEX_PATH):
        shutil.rmtree(FAISS_INDEX_PATH)
        return True
    return False
