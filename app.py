import tempfile
from urllib.request import urlopen
from urllib.error import URLError

import streamlit as st

from modules.chatbot import NeuroVault

st.set_page_config(
    page_title="NeuroVault AI",
    page_icon="✦",
    layout="wide",
)

def ollama_status():
    try:
        with urlopen("http://localhost:11434/api/tags", timeout=2) as r:
            return r.status == 200
    except URLError:
        return False
    except Exception:
        return False

st.markdown("""
<style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(59,130,246,0.25), transparent 28%),
            radial-gradient(circle at top right, rgba(168,85,247,0.22), transparent 22%),
            linear-gradient(135deg, #07111f 0%, #0f172a 45%, #111827 100%);
        color: #e5e7eb;
    }

    .block-container {
        max-width: 1320px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    .hero {
        padding: 1.4rem 1.5rem;
        border-radius: 26px;
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.10);
        box-shadow: 0 20px 60px rgba(0,0,0,0.25);
        backdrop-filter: blur(14px);
        margin-bottom: 1rem;
    }

    .hero h1 {
        margin: 0;
        font-size: 2.7rem;
        letter-spacing: 0.2px;
        line-height: 1.05;
    }

    .hero p {
        margin: 0.5rem 0 0 0;
        font-size: 1.05rem;
        color: rgba(229,231,235,0.82);
    }

    .glass {
        padding: 1rem 1rem;
        border-radius: 20px;
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 12px 34px rgba(0,0,0,0.16);
    }

    .stChatMessage {
        border-radius: 18px;
    }

    .stTextInput input, .stChatInput textarea {
        border-radius: 16px !important;
        background: rgba(255,255,255,0.08) !important;
        color: white !important;
        font-size: 1.02rem !important;
        padding: 0.9rem 1rem !important;
    }

    .stButton button {
        border-radius: 14px !important;
        background: linear-gradient(90deg, #2563eb, #7c3aed) !important;
        color: white !important;
        border: 0 !important;
        padding: 0.65rem 1rem !important;
        font-weight: 700 !important;
    }

    .stFileUploader {
        border-radius: 18px;
    }

    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(15,23,42,0.96), rgba(17,24,39,0.96));
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    .badge {
        display: inline-block;
        padding: 0.35rem 0.7rem;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 700;
        letter-spacing: 0.3px;
        background: rgba(34,197,94,0.18);
        color: #86efac;
        border: 1px solid rgba(34,197,94,0.22);
    }

    .badge-off {
        display: inline-block;
        padding: 0.35rem 0.7rem;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 700;
        letter-spacing: 0.3px;
        background: rgba(239,68,68,0.14);
        color: #fca5a5;
        border: 1px solid rgba(239,68,68,0.22);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>NeuroVault AI</h1>
    <p>Recherche documentaire locale, rapide, élégante, connectée à Ollama.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## État du moteur")
    if ollama_status():
        st.markdown('<span class="badge">Ollama connecté</span>', unsafe_allow_html=True)
        st.write("API locale disponible sur `localhost:11434`.")
    else:
        st.markdown('<span class="badge-off">Ollama indisponible</span>', unsafe_allow_html=True)
        st.write("Lance `ollama serve` dans un autre terminal.")
        st.code("ollama serve", language="bash")
        st.stop()

    st.markdown("## Modèles")
    st.write("Génération : `gemma3`")
    st.write("Embeddings : `nomic-embed-text`")

left, right = st.columns([1.15, 0.85], gap="large")

with left:
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Importer un fichier", type=["pdf", "txt", "docx"])
    index_btn = st.button("Indexer le document")
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.markdown("### Mode d’emploi")
    st.write("1. Charger un document")
    st.write("2. Cliquer sur Indexer")
    st.write("3. Poser une question")
    st.markdown('</div>', unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

try:
    bot = NeuroVault()
except Exception as e:
    st.error(f"Erreur de chargement du moteur: {e}")
    st.stop()

if uploaded_file and index_btn:
    suffix = "." + uploaded_file.name.split(".")[-1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    with st.spinner("Indexation en cours..."):
        try:
            bot.build_database(tmp_path)
            st.success("Document indexé avec succès")
        except Exception as e:
            st.error(f"Indexation impossible: {e}")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("Écris ta question")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Recherche et génération..."):
            try:
                result = bot.ask(question)
                answer = result["answer"]
            except Exception as e:
                answer = f"Erreur Ollama / RAG: {e}"
            st.write(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})