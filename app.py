import chainlit as cl
import asyncio
from langchain_ollama import ChatOllama

# 1. Evento acionado assim que o usuário abre a página do chat
@cl.on_chat_start
async def start():
    # Inicializamos uma lista vazia na sessão do usuário para guardar o histórico
    cl.user_session.set("historico_mensagens", [])

    model = ChatOllama(model="gpt-oss:120b-cloud",base_url="http://127.0.0.1:11434")

    cl.user_session.set("model", model)
     
    # Enviamos a mensagem de boas-vindas
    await cl.Message(
        content="Olá! Sou seu assistente virtual. Como posso ajudar com o seu projeto hoje?"
    ).send()

# 2. Evento acionado toda vez que o usuário envia uma mensagem
@cl.on_message
async def main(message: cl.Message):

    model = cl.user_session.get("model")
    response = await model.ainvoke(message.content)
    await cl.Message(content=response.content).send()

    