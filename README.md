<<<<<<< HEAD
# Agentic-Bot
A simple Telegram bot that answers questions using your own documents.  
=======
# Telegram RAG Bot

A simple Telegram bot that answers questions using your own documents.  
You ask something in plain English, and the bot looks up relevant content from a local knowledge base before generating a response.

---

##  What it can do

- `/ask <query>`  
  Ask questions and get answers grounded in your documents

- `/summarize`  
  Get a quick summary of the content used in the last answer

- `/history`  
  See your last 3 questions and responses

- `/help`  
  View available commands

---

##  How it works (in short)

- Your documents are stored locally (`.md` / `.txt`)
- They’re split into chunks and embedded using `all-MiniLM-L6-v2`
- Stored in ChromaDB for fast similarity search
- When you ask a question:
  1. Query is embedded
  2. Relevant chunks are retrieved
  3. An LLM generates an answer using that context

---

## Key features

- **Local embeddings**  
  Uses `all-MiniLM-L6-v2` (no external embedding API needed)

- **Persistent vector DB**  
  ChromaDB stores embeddings locally

- **Query caching**  
  Repeated queries are served instantly (10-minute cache)

- **Source transparency**  
  Every answer shows which documents were used

- **Flexible LLM**  
  Works with OpenAI (default) or local models via Ollama

---

## 🗂 Project structure

```
telegram-rag-bot/
├── app.py
├── src/
│   ├── bot.py
│   ├── rag_engine.py
│   └── history.py
├── knowledge_base/
├── data/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## Getting started

Install dependencies:

```
pip install -r requirements.txt
```

Run the bot:

```
python app.py
```

On startup, it will:
- Load the embedding model (first time only)
- Process documents from `knowledge_base/`
- Start listening for Telegram messages

---

## Adding documents

1. Drop `.md` or `.txt` files into `knowledge_base/`
2. Restart the bot (or reload programmatically)

New content will be indexed automatically.

---

## Example

**User:**
```
/ask What is RAG?
```

**Bot:**
```
RAG (Retrieval-Augmented Generation) improves LLM responses by 
retrieving relevant information from a knowledge base before generating an answer.
```

---

## Configuration

All settings are in `.env`:

- TELEGRAM_BOT_TOKEN → your bot token  
- LLM_MODEL → model used for answers  
- EMBED_MODEL → embedding model  
- TOP_K → number of chunks retrieved  
- CHUNK_SIZE → chunk length  
- CHUNK_OVERLAP → overlap between chunks  
- KNOWLEDGE_DIR → documents folder  
- CHROMA_PATH → DB location  

---

## Tech stack

- Embeddings: all-MiniLM-L6-v2  
- Vector DB: ChromaDB  
- LLM: configurable (  Groq API )  
- Telegram API: python-telegram-bot  

---

## 📌 Requirements

- Python 3.11+
- ~500 MB disk space
- Telegram bot token (via BotFather)
>>>>>>> d934c31 (app v1)
