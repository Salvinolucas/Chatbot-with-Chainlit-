import chainlit as cl

from documentos import carregar_de_anexos
from rag import criar_modelo_chat, indexar, perguntar, responder_chat

MENSAGEM_INICIAL = (
    "Olá! Faça perguntas diretas ou anexe **PDF ou TXT** pelo ícone 📎 "
    "para conversar sobre o conteúdo."
)


def mensagem_apos_upload(nomes: list[str], erros: list[str], substituiu_indice: bool) -> str:
    lista = ", ".join(f"**{n}**" for n in nomes)
    texto = f"Arquivo(s) {lista} processado(s) com sucesso!"
    if substituiu_indice:
        texto += "\n\nO índice anterior foi substituído pelos novos arquivos."
    if erros:
        texto += "\n\nAlguns arquivos não foram processados:\n" + "\n".join(f"- {e}" for e in erros)
    return texto


@cl.on_chat_start
async def start():
    cl.user_session.set("model", criar_modelo_chat())
    await cl.Message(content=MENSAGEM_INICIAL).send()


@cl.on_message
async def main(message: cl.Message):
    model = cl.user_session.get("model")
    pergunta = (message.content or "").strip()
    anexos = message.elements or []

    if anexos:
        await processar_anexos(model, pergunta, anexos)
        return

    await responder_mensagem(model, pergunta)


async def processar_anexos(model, pergunta: str, anexos: list):
    substituiu = cl.user_session.get("rag_chain") is not None

    async with cl.Step(name="Lendo e Indexando Documento") as step:
        step.input = ", ".join(a.name for a in anexos)
        docs, nomes, erros = await carregar_de_anexos(anexos)

        if not docs:
            detalhe = "\n".join(f"- {e}" for e in erros) or "- Nenhum arquivo válido."
            await cl.Message(content=f"Não foi possível indexar os arquivos.\n{detalhe}").send()
            return

        rag, total = await indexar(model, docs)
        cl.user_session.set("rag_chain", rag)
        step.output = f"{len(nomes)} arquivo(s), {total} trechos indexados."

    corpo = mensagem_apos_upload(nomes, erros, substituiu)
    if pergunta:
        async with cl.Step(name="Consultando Base Vetorial") as step:
            step.input = pergunta
            resposta = await perguntar(rag, pergunta)
            step.output = "Busca concluída."
        await cl.Message(content=f"{corpo}\n\n**Resposta:**\n{resposta}").send()
    else:
        await cl.Message(content=f"{corpo}\n\nO que você quer saber sobre eles?").send()


async def responder_mensagem(model, pergunta: str):
    rag = cl.user_session.get("rag_chain")

    if not pergunta:
        aviso = (
            "Envie uma pergunta sobre o documento."
            if rag
            else "Envie uma mensagem ou anexe um PDF/TXT."
        )
        await cl.Message(content=aviso).send()
        return

    if rag:
        async with cl.Step(name="Consultando Base Vetorial") as step:
            step.input = pergunta
            resposta = await perguntar(rag, pergunta)
            step.output = "Busca concluída."
        await cl.Message(content=resposta).send()
        return

    await cl.Message(content=await responder_chat(model, pergunta)).send()
