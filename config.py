import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    ollama_url: str = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
    modelo_chat: str = os.getenv("MODELO_CHAT", "gpt-oss:120b-cloud")
    modelo_embed: str = os.getenv("MODELO_EMBED", "nomic-embed-text")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "750"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "150"))
    retrieval_k: int = int(os.getenv("RETRIEVAL_K", "3"))
    temperatura: float = float(os.getenv("TEMPERATURA", "0"))

    prompt_sistema: str = (
        "Você é um assistente focado estritamente nos documentos fornecidos.\n"
        "Use APENAS o seguinte contexto para responder à pergunta.\n"
        "Se a resposta não estiver no contexto, diga "
        "'Não possuo essa informação no documento fornecido'.\n"
        "Não invente informações e não use conhecimento externo.\n\n"
        "Contexto:\n{context}"
    )

    extensoes_suportadas: frozenset[str] = frozenset({".pdf", ".txt"})


config = Config()
