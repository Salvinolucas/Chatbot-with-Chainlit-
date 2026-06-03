import asyncio
from pathlib import Path
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from langchain_core.documents import Document
from config import config

_LOADERS = {
    ".pdf": PyMuPDFLoader,
    ".txt": lambda caminho: TextLoader(caminho, encoding="utf-8"),
}


def loader_para(caminho: str):
    factory = _LOADERS.get(Path(caminho).suffix.lower())
    return factory(caminho) if factory else None


async def carregar_de_anexos(elements: list) -> tuple[list[Document], list[str], list[str]]:
    documentos: list[Document] = []
    processados: list[str] = []
    falhas: list[str] = []

    for el in elements:
        if not el.path:
            falhas.append(f"{el.name}: caminho inválido.")
            continue

        ext = Path(el.path).suffix.lower()
        if ext not in config.extensoes_suportadas:
            falhas.append(f"{el.name}: use PDF ou TXT.")
            continue

        loader = loader_para(el.path)
        try:
            documentos.extend(await asyncio.to_thread(loader.load))
            processados.append(el.name)
        except OSError as err:
            falhas.append(f"{el.name}: {err}")

    return documentos, processados, falhas
