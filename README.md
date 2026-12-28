# data-ai-assistant

An AI assistant that answers questions about the documentation of my data engineering project
[shop-pipeline](https://github.com/grishina97/shop-pipeline) (Databricks, Lakeflow, dbt, CI/CD).

It is a learning project, built in stages:

| Stage | What | Status |
|---|---|---|
| 1 | **RAG assistant** over the project documentation, with evals | ✅ done |
| 2 | **Text-to-SQL agent** that queries the dbt marts and explains the result | ⏳ next |
| 3 | Move to **Azure AI Foundry** (Azure OpenAI, Azure AI Search, evals and monitoring) | planned |

## How it works (stage 1: RAG)

```mermaid
flowchart LR
    subgraph Ingest["ingest.py (run once)"]
        D["data/docs<br/>README, dbt .yml files"] --> C["split into chunks<br/>~800 characters"]
        C --> E["embeddings<br/>all-MiniLM-L6-v2"]
        E --> V[("Chroma<br/>local vector DB")]
    end
    subgraph Ask["ask.py"]
        Q[question] --> S["semantic search<br/>top 8 chunks"]
        V --> S
        S --> P["prompt:<br/>rules + chunks + question"]
        P --> L["OpenAI gpt-4o-mini"]
        L --> A["answer + source files"]
    end
```

1. **Ingest:** documents from `data/docs` are split into chunks. Chroma turns each chunk into an embedding
   (a vector that captures its meaning) and stores it locally.
2. **Retrieve:** the question is embedded the same way, and Chroma returns the 8 most similar chunks.
3. **Generate:** the model gets a system prompt with rules, the retrieved chunks and the question.
   It answers **only from the context**, names the source file, and says "I don't know" when the answer
   is not in the documents (a simple guardrail against made-up answers).

## Evals

`evals.json` holds 15 questions with words the answer must contain, including two questions whose answer
is not in the documents (the assistant must say it does not know). `run_evals.py` asks every question
and prints PASS / FAIL with the missing words, the retrieved sources and the answer.

| Change | Result |
|---|---|
| First version: 4 chunks, basic prompt | 13/15 |
| Eval fixed: the model writes "Not null test", the check looked for `not_null` | 14/15 |
| `n_results` 4 → 8: the chunk with "Frankfurter API" was 7th in the search (found with `search_debug.py`) | the right chunk is now in the context, but the model answered "ECB" |
| Prompt: "use the exact names from the context: tools, APIs, models, tests" | **15/15** |

Each failure pointed to a different part of the system: the **test**, the **retrieval** or the **prompt**.

## Project structure

```text
data/docs/         # source documents: shop-pipeline README and dbt .yml files
hello.py           # first call to the OpenAI API
ingest.py          # documents -> chunks -> embeddings -> Chroma
ask.py             # ask(question): search + prompt + answer; can also be run directly
run_evals.py       # runs all questions from evals.json and prints the score
search_debug.py    # shows which chunks the search returns for a question, with distances
evals.json         # test questions with expected words
requirements.txt   # pinned library versions
```

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate                 # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

Create a `.env` file (it is in `.gitignore` and never committed):

```
OPENAI_API_KEY=sk-...
```

Then:

```bash
python ingest.py        # build the vector DB in chroma_db/
python ask.py           # ask a question in the terminal
python run_evals.py     # run the evals
```

Note: `chromadb` needs `tokenizers<1.0`; the versions in `requirements.txt` are pinned for this reason.

## Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.13 |
| LLM | OpenAI API, `gpt-4o-mini` |
| Embeddings and vector DB | Chroma (local), default `all-MiniLM-L6-v2` embeddings |
| Quality | keyword-based evals (`run_evals.py`) |
| Secrets | `.env` with `python-dotenv`, excluded from Git |

## Next steps

- Stage 2: a text-to-SQL agent with tools (`get_schema`, `run_sql`) and SQL guardrails
  (only `SELECT`, row limit, only the marts schema).
- LLM-as-judge evals next to the keyword checks.
- Try smaller chunks or hybrid (keyword + semantic) search and compare with the evals.