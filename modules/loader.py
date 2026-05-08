# modules/loader.py
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader

def load_document(path: str):
    path = path.lower()
    if path.endswith(".pdf"):
        loader = PyPDFLoader(path)
    elif path.endswith(".txt"):
        loader = TextLoader(path, encoding="utf-8")
    elif path.endswith(".docx"):
        loader = Docx2txtLoader(path)
    else:
        raise ValueError("Format non supporté: pdf, txt, docx")
    return loader.load()