
import asyncio
import os
from pathlib import Path

import httpx
import streamlit as st


def configure_secrets():
    from streamlit.errors import StreamlitSecretNotFoundError

    try:
        secrets = st.secrets.to_dict()
    except StreamlitSecretNotFoundError:
        from dotenv import load_dotenv
        load_dotenv(Path(__file__).resolve().parents[2] / ".env")
        return

    for key in (
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "SUPABASE_ANON_KEY",
        "SUPABASE_JWT_SECRET",
        "GROQ_API_KEY",
    ):
        if key in secrets:
            os.environ[key] = str(secrets[key])


@st.cache_resource
def get_backend():
    configure_secrets()

    from backend.main import app

    # Do not load AI models during login or profile retrieval.
    app.state.nlp = None
    app.state.embedder = None
    app.state.models_loaded = False

    return app


@st.cache_resource
def load_ai_models():
    from backend.core.config import (
        SPACY_MODEL_PRIMARY,
        SPACY_MODEL_SECONDARY,
        SENTENCE_TRANSFORMER_MODEL,
    )

    nlp = None
    embedder = None

    try:
        import spacy

        try:
            nlp = spacy.load(SPACY_MODEL_PRIMARY)
        except OSError:
            nlp = spacy.load(SPACY_MODEL_SECONDARY)

    except Exception as exc:
        print(f"spaCy loading warning: {exc}")

    try:
        from sentence_transformers import SentenceTransformer

        embedder = SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)

    except Exception as exc:
        print(f"SentenceTransformer loading warning: {exc}")

    return nlp, embedder


def ensure_models_loaded():
    app = get_backend()

    if not app.state.models_loaded:
        nlp, embedder = load_ai_models()

        app.state.nlp = nlp
        app.state.embedder = embedder
        app.state.models_loaded = True

    return app


def request(method, path, **kwargs):
    app = get_backend()

    async def send():
        transport = httpx.ASGITransport(app=app)

        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://backend",
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())
