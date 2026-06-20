# Legal Document Assistant

A RAG-powered assistant that helps everyday users in India understand legal documents — rental agreements, NDAs, and data protection law — in plain language. Runs entirely locally: no document content is ever sent to an external API.

Built as a hands-on project to learn the full RAG pipeline: chunking, embedding, vector storage, retrieval, agentic tool use, and prompt engineering.

## Why this exists

Most people sign legal documents — rental agreements, NDAs, employment contracts — without fully understanding them, and don't have easy access to a lawyer for quick questions. This assistant lets a general consumer upload a legal document and ask plain-language questions about it, with answers grounded in the actual document text (not the model's general knowledge).

## Tech Stack

- **LLM:** Mistral (via Ollama, local)
- **Embeddings:** nomic-embed-text (via Ollama, local)
- **Vector store:** ChromaDB (persistent, local)
- **Orchestration:** LangChain (ReAct agent, custom prompt, tool use, memory)
- **Backend:** FastAPI
- **Frontend:** React

## Architecture

```
PDF upload → chunking (RecursiveCharacterTextSplitter) → embedding (nomic-embed-text)
→ ChromaDB storage → [user query] → embed query → similarity search → relevance filter
→ retrieved chunks passed to agent → Mistral generates grounded answer with source citation
```

The agent is a custom LangChain ReAct agent (not the default hub prompt) with two tools:
- `search_legal_docs` — retrieves relevant chunks from ChromaDB, filtered by a distance threshold so irrelevant matches are rejected rather than passed to the LLM
- `list_documents` — lists available documents directly from the filesystem (no LLM call needed)

A custom system prompt enforces: always search before answering, never answer from general knowledge, cite sources, refuse out-of-scope questions, and explain things in plain language rather than legal jargon.

## Setup

### Prerequisites
- Python 3.9+
- Node.js + npm
- [Ollama](https://ollama.com) installed locally

### Backend

```bash
# Pull required models
ollama pull mistral
ollama pull nomic-embed-text

# Install Python dependencies
pip install -r requirements.txt

# Add legal documents (PDF) to the documents/ folder, then ingest
python3 ingestion.py

# Start the API
uvicorn main:app --reload
```

API runs at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd legal-doc-frontend
npm install
npm start
```

Runs at `http://localhost:3000`.

## Known Limitations

This is a learning project, not a production system. Documented here intentionally, since understanding *why* something breaks is as valuable as having it work.

**Retrieval is biased toward larger documents.** ChromaDB returns the top-N closest chunks by distance, with no awareness of document balance. A 21-page document that produces 79 chunks will dominate retrieval results over a 2-page document that produces 4 chunks, even when the smaller document has the more relevant answer. Verified empirically: a query about rental notice periods returned zero chunks from the rental agreement (4 chunks total) and only chunks from an unrelated, larger document, even at `n_results=5`.

*Proposed fix:* metadata-based filtering (let the agent or a routing step narrow search to a specific document first) or hybrid search combining keyword and vector matching.

**Mistral doesn't always follow the "always search first" instruction.** Despite an explicit prompt rule, the agent occasionally answers directly from its own knowledge without calling `search_legal_docs`, particularly for questions it's confident about. Larger or more instruction-tuned models would likely follow this more reliably.

**Mistral can misattribute retrieved context.** In testing, a real quote was retrieved correctly but applied to answer a different question than the one it actually addressed — a known small-model RAG failure mode, not a retrieval bug.

**Distance thresholds are empirical, not theoretical.** The relevance cutoff (350) was found by testing real queries and observing the gap between relevant and irrelevant distance scores for this embedding model, not derived analytically. It would need re-tuning for a different embedding model or document set.

## Possible Future Work

- Metadata filtering or hybrid search to fix document-size retrieval bias
- Re-ranking retrieved chunks before passing to the LLM
- Streaming responses in the frontend
- Larger/more capable LLM for more reliable instruction-following
- Expanded, more complete document set (current set includes a few real India-specific legal documents: DPDP Act 2023, an NDA template, a residential rental agreement)

## Disclaimer

This tool provides general information based on the documents it's given. It is not a substitute for professional legal advice.
