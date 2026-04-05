# Parking Chatbot - Stage 1 (SQLite + FAISS, no Docker)

A practical Stage 1 implementation of a parking assistant chatbot using a Retrieval-Augmented Generation (RAG) architecture with Python, LangChain/LangGraph-inspired orchestration, **FAISS** for local vector search, **SQLite** for dynamic parking data, guardrails, evaluation utilities, automated tests, and CI.

## Why this version

This version is designed for simple local execution on a student laptop:

- **No Docker required**
- **No PostgreSQL required**
- **No cloud vector database required**
- Works fully offline with a local FAISS index and SQLite database

It still covers the Stage 1 requirements:

1. **Basic RAG chatbot architecture** for parking information
2. **Vector database integration** using **FAISS** for static knowledge
3. **Interactive reservation flow** collecting user data
4. **Guardrails** to prevent exposure of sensitive information
5. **Evaluation utilities** for latency, Recall@K, and Precision@K

## Architecture

- **Static data** → FAISS local vector index
  - parking FAQ
  - booking rules
  - location
  - general parking information
- **Dynamic data** → SQLite
  - working hours
  - prices
  - parking space availability
  - reservation records
- **Workflow/orchestration** → LangGraph-style routing layer
- **LLM orchestration** → LangChain-compatible structure
- **Human in the loop** → completed reservations are stored with status `PENDING_ADMIN_CONFIRMATION`

## Project structure

```text
app/
  chatbot.py           # intent handling + response composition
  config.py            # application settings
  evaluation.py        # latency / precision / recall helpers
  guardrails.py        # PII + sensitive-content filtering
  knowledge_base.py    # FAISS retriever + local embeddings + safe context retrieval
  langgraph_flow.py    # simple graph-style routing layer
  models.py            # state and reservation models
  reservation.py       # reservation field collection logic
  sqlite_store.py      # SQLite setup and dynamic parking data access
data/
  static/parking_faq.md
  dynamic/seed.sql
tests/
.github/workflows/ci.yml
main.py
requirements.txt
```

## Quick start

### 1. Create a virtual environment

#### Windows PowerShell
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### macOS / Linux
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the demo

```bash
python main.py
```

Expected output will include working hours, availability, and other parking information.

### 4. Run tests

```bash
pytest
```

## How the solution works

### Information requests

Example questions:
- `What are your working hours?`
- `Where is the parking located?`
- `What is the price?`
- `How many spaces are available?`

Flow:
1. The chatbot detects the intent.
2. Static knowledge is retrieved from FAISS.
3. Dynamic values are read from SQLite.
4. Guardrails remove unsafe chunks.
5. The final answer is returned.

### Reservation requests

The reservation flow collects:
- first name
- last name
- car number
- reservation start
- reservation end

When all fields are present:
- the reservation is saved in SQLite
- the status is set to `PENDING_ADMIN_CONFIRMATION`
- the chatbot informs the user that a human administrator must confirm it

### Guardrails

Implemented protections:
- filtering of sensitive keywords such as `password`, `secret`, `token`, `api_key`
- PII redaction for emails and long number patterns
- filtering of unsafe retrieval chunks before response generation

### Evaluation

Implemented metrics:
- **Recall@K**
- **Precision@K**
- **Latency measurement**

## Example submission text

```text
Repository:
https://github.com/YOUR_USERNAME/parking-chatbot-stage1

The repository contains:
- Stage 1 parking chatbot implemented in Python
- RAG-based architecture with local FAISS vector search and SQLite dynamic storage
- Interactive reservation flow with human-in-the-loop confirmation
- Guardrails to prevent sensitive data exposure
- Evaluation utilities (latency, Recall@K, Precision@K)
- Automated tests and CI workflow
- README with setup, usage, and architecture description
```

## Notes for the reviewer

This implementation intentionally uses a lightweight local setup instead of Dockerized services so it is easy to run and demonstrate during review. The code keeps clear extension points for replacing SQLite with PostgreSQL and FAISS with Milvus/Pinecone/Weaviate in later stages.
