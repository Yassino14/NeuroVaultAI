# modules/rag_pipeline.py
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_classic.chains.combine_documents.stuff import create_stuff_documents_chain

PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Tu es un assistant expert. Réponds en français, de façon claire, concise et exacte. Utilise uniquement le contexte fourni. Si la réponse n'est pas dans le contexte, dis que tu ne sais pas."),
    ("human", "Contexte:\n{context}\n\nQuestion:\n{input}")
])

def create_rag_chain(retriever):
    llm = ChatOllama(model="gemma3", temperature=0.2)
    question_answer_chain = create_stuff_documents_chain(llm, PROMPT)
    return create_retrieval_chain(retriever, question_answer_chain)