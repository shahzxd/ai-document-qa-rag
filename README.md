# AI Document Q&A Assistant (RAG)

Full stack assistant that answers questions from uploaded documents. Every answer includes
source references to the passages it was based on, so responses can be verified and
hallucination risk is reduced.

**Stack:** Python, FastAPI, ChromaDB (vector database), Anthropic Claude API, React (Vite)

## How it works

1. **Upload**: a PDF/TXT/MD file is parsed and split into overlapping chunks (`chunking.py`).
2. **Embed and store**: chunks are embedded and saved in a persistent Chroma vector store (`rag.py`).
3. **Retrieve**: the question is embedded and the top matching passages are fetched.
4. **Answer**: the passages are passed to the LLM as numbered context; it must cite them inline and
   say so if the answer is not in the documents.
5. **Verify**: the React UI shows the retrieved source passages next to each answer.

## Run it

```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env      # add your ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8000

# frontend (new terminal)
cd frontend
npm install
npm run dev                  # http://localhost:5173
```

The first upload downloads Chroma's small default embedding model, so it needs internet once.

## Tests

```bash
cd backend && pytest
```

## Ideas to extend

- Per-document filtering and deletion
- Streaming answers
- Reranking retrieved passages
