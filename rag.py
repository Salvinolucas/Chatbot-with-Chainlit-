import asyncio

from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import config

_prompt = ChatPromptTemplate.from_messages([
    ("system", config.prompt_sistema),
    ("human", "{input}"),
])

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=config.chunk_size,
    chunk_overlap=config.chunk_overlap,
)


def criar_modelo_chat() -> ChatOllama:
    return ChatOllama(
        model=config.modelo_chat,
        base_url=config.ollama_url,
        temperature=config.temperatura,
    )


async def indexar(model: ChatOllama, documentos: list[Document]):
    chunks = await asyncio.to_thread(_splitter.split_documents, documentos)
    embeddings = OllamaEmbeddings(
        model=config.modelo_embed,
        base_url=config.ollama_url,
    )

    def montar_store():
        store = FAISS.from_documents(chunks, embeddings)
        retriever = store.as_retriever(search_kwargs={"k": config.retrieval_k})
        qa = create_stuff_documents_chain(model, _prompt)
        return create_retrieval_chain(retriever, qa), len(chunks)

    cadeia, total_chunks = await asyncio.to_thread(montar_store)
    return cadeia, total_chunks


async def perguntar(cadeia, texto: str) -> str:
    resultado = await cadeia.ainvoke({"input": texto})
    return resultado["answer"]


async def responder_chat(model: ChatOllama, texto: str) -> str:
    resposta = await model.ainvoke(texto)
    return resposta.content
