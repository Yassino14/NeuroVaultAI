import os
import pickle

from langchain_community.vectorstores import FAISS
from modules.embeddings import get_embeddings

DB_PATH = "database/faiss_index"

def create_vector_store(chunks):

    if not chunks:
        raise ValueError("Aucun chunk valide")

    embeddings = get_embeddings()

    texts = []
    metadatas = []

    for chunk in chunks:
        text = chunk.page_content.strip()

        if text:
            texts.append(text)
            metadatas.append(chunk.metadata)

    if not texts:
        raise ValueError("Textes invalides")

    vector_store = FAISS.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas
    )

    os.makedirs(DB_PATH, exist_ok=True)

    vector_store.save_local(DB_PATH)

    return vector_store

def load_vector_store():

    embeddings = get_embeddings()

    return FAISS.load_local(
        DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )