# RAG Answer Quality Lab

A retrieval-augmented generation (RAG) system for backend engineering questions. Ask a question, follow a citation to its supporting quote, and inspect the other passages retrieved. A standalone evaluator measures how often retrieval finds an expected document and how well the evidence supports the generated claims.

The collection contains 26 original Markdown guides covering Python and FastAPI, Node.js and Express, PostgreSQL and SQL, indexing and transactions, Redis and caching, REST API design, authentication and JWTs, and Docker and backend architecture. [Document catalog](data/metadata.json)

## How it works

1. The Python backend splits each Markdown section into passages, creates local embeddings with Sentence Transformers, and indexes them in FAISS.
2. In the React and TypeScript interface served by Vite, type a question or select a “Try asking” suggestion. Selecting a suggestion fills the input so you can edit it before pressing **Ask**.
3. FastAPI validates the request with Pydantic and retrieves the four nearest passages by default. Gemini receives the passages that meet the cosine similarity threshold.
4. For each generated claim, the backend verifies that its cited passage contains the quoted text. The interface displays the answer with numbered citations, supporting quotes, and expandable retrieved context. It reports insufficient information when the available passages cannot support an answer.

## Project structure

| Directory | Contents |
| --- | --- |
| `backend/` | API, document ingestion, retrieval, and answer generation |
| `data/` | Technical documents and their source catalog |
| `evaluation/` | Benchmark questions, scoring, and saved results |
| `frontend/` | Question form, answers, citations, and retrieved context |
| `tests/` and `docs/` | Automated checks and failure analysis |

## Run locally on Windows

Use 64-bit Python 3.11–3.13 and Node.js 22.12 or newer. From the repository root, install dependencies once.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix frontend ci
```

For live answers, copy `.env.example` to `.env` and set `GEMINI_API_KEY` using a free-tier project. Retrieval and the default evaluation run locally. The first retrieval downloads the embedding model if it is missing from the cache.

Start the backend from the repository root.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
```

In a second PowerShell terminal at the repository root, start the frontend and open [the local interface](http://127.0.0.1:5173).

```powershell
npm --prefix frontend run dev
```

## Evaluation

The full live evaluation processed all 37 benchmark questions. For the 34 answerable questions, retrieval counts as a hit when any of the top four passages comes from an expected document. The other three questions test whether the system abstains when the corpus lacks an answer. [Evaluation questions](evaluation/questions.json)

For faithfulness, the judge checks each generated claim against the same passages the generator received. The overall score divides the number of supported claims by the number judged. Abstentions contribute zero claims.

| Metric | Measured result |
| --- | --- |
| Questions processed | 37 |
| Retrieval hit rate @4 | 34/34 answerable questions (100%) |
| Answer faithfulness | 39/39 judged claims supported (100%) |
| Correct abstentions | 3/3 |
| Skipped questions | 0 |

The same Gemini model generated and judged the answers. Faithfulness measures support for stated claims. Q14 illustrates the separate issue of completeness. Both claims were supported, but the answer omitted how an in-flight reader can put stale data back into the cache after invalidation. [Full live results](evaluation/full-live-2026-12-17/summary.md) · [Failure analysis](docs/FAILURE_ANALYSIS.md)
