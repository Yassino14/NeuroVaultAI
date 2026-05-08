# modules/chatbot.py
from modules.loader import load_document
from modules.splitter import split_documents
from modules.vector_store import create_vector_store, load_vector_store
from modules.rag_pipeline import create_rag_chain

class NeuroVault:
    def build_database(self, path: str):
        docs = load_document(path)
        chunks = split_documents(docs)
        create_vector_store(chunks)

    def ask(self, question: str):
        vector_store = load_vector_store()
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        rag_chain = create_rag_chain(retriever)
        return rag_chain.invoke({"input": question})