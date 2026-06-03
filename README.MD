# Chat com PDF (Chainlit + Ollama)

Você envia um PDF ou TXT e faz perguntas sobre o conteúdo. O programa usa o Ollama na sua máquina (não precisa de API paga).

## O que você precisa ter instalado

- [Python](https://www.python.org/downloads/)
- [Ollama](https://ollama.com)

## Primeira vez (só uma vez)

Abra o terminal na pasta do projeto e rode, um comando por vez:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull nomic-embed-text
ollama pull gpt-oss:120b-cloud
```

## Toda vez que for usar

```powershell
.\venv\Scripts\Activate.ps1
chainlit run app.py -w
```

Abra no navegador: **http://localhost:8000**

1. Clique no ícone de clipe e anexe PDF ou TXT  
2. Espere processar  
3. Faça sua pergunta  

## Arquivos principais

| Arquivo | Para que serve |
|---------|----------------|
| `app.py` | Tela do chat |
| `config.py` | Modelos e tamanho dos trechos de texto |
| `documentos.py` | Lê PDF e TXT |
| `rag.py` | Busca no documento e gera a resposta |

## Mudar modelos ou tamanho dos trechos

Edite `config.py` (linhas com `modelo_chat`, `modelo_embed`, `chunk_size`, `chunk_overlap`).


