# Security RAG Assistant

*Incident response and ISO 27001, with cited answers.*

A **RAG (retrieval-augmented generation) assistant for incident response**. Ask it a security question and it searches a knowledge base of NIST incident-response guidance, MITRE ATT&CK techniques and SOC playbooks, answers **only from what it found**, **cites every source**, and maps the answer to the relevant **ISO/IEC 27001:2022 Annex A controls**.

If the answer isn't in its knowledge base, it says so instead of guessing.

**No API key needed.** It runs out of the box with keyword search and an extractive answerer, or with real local models through [Ollama](https://ollama.com).

![Security RAG Assistant architecture](docs/images/architecture.png)

## Quick start

Requires Python 3.10+.

```bash
git clone https://github.com/<your-username>/security-rag-assistant.git
cd security-rag-assistant
pip install -r requirements.txt

python -m secrag "An attacker logged in successfully after a brute force attack on a service account. What should we do, and which ISO 27001 controls apply?"
python -m evals.run_evals
python -m pytest -q
```

Output:

```
If an attacker logged in successfully after a brute force, treat the account as compromised. [1]
Disable the account, reset its password and revoke any active sessions. [1] Block the source IP. [1]

Related ISO 27001 controls:
  - 5.16 Identity management [4]
  - 5.26 Response to information security incidents [5]
  - 8.2 Privileged access rights [6]

Sources:
  [1] playbooks.md - Brute force: successful logon
  [2] attack-techniques.md - T1078 Valid Accounts
  ...
```

Ask something the knowledge base doesn't cover:

```
$ python -m secrag "What is our annual cybersecurity budget?"
That's not in my sources.
```

Add `--show-chunks` to see which chunks were retrieved and how each search method ranked them.

## Using real local models (still no API key)

```bash
curl -fsSL https://ollama.com/install.sh | sh     # Linux / WSL; macOS: download from ollama.com
ollama pull nomic-embed-text                       # embedding model (meaning-based search)
ollama pull llama3.1:8b                            # model that writes the answer

python -m secrag "How can we stop malware from talking to its controller?" --embedder ollama --llm ollama
python -m evals.run_evals --embedder ollama --llm ollama
```

Embeddings are cached in `.cache/` and only rebuilt when the knowledge base changes.

## How a question is answered

1. **Knowledge base.** Four markdown files in `knowledge_base/`: NIST incident-response summary, ATT&CK techniques, SOC playbooks, and an ISO 27001 control map.
2. **Chunking.** Each file is split at its headings into small, single-topic chunks, each labelled with its file, section, framework and an ID such as `iso:5.26` or `attack:t1110`.
3. **Indexing.** Every chunk goes into a **keyword index (BM25)**, which is good at exact terms like `4624`, `T1110` or `5.26`, and gets a **vector**, which captures meaning so different wording can still match.
4. **Hybrid search.** The question is searched both ways, and the two ranked lists are merged with **reciprocal rank fusion**. Chunks ranked well by both methods rise to the top. The top 4 are kept.
5. **Refusal check.** If even the best chunk is a weak match, the assistant answers *"That's not in my sources"* instead of guessing.
6. **Answer.** The answer is written **only** from the retrieved chunks, with every fact cited as `[1]`, `[2]`.
7. **Citation check.** Every citation must point to a chunk that was actually retrieved. Made-up source numbers are flagged.
8. **Control mapping.** A second search, filtered to the ISO 27001 control map only, finds the controls related to the question and the best chunk.

## Two modes

| Part | Default (no install) | Ollama (real local models) |
|---|---|---|
| Keyword search | BM25 | BM25 |
| Vectors | TF-IDF word-count vectors. A stand-in that matches shared words, not meaning | `nomic-embed-text` embeddings that match meaning |
| Answer | **Extractive**: quotes the best-matching sentences with citations. No AI involved | `llama3.1:8b` writes the answer from the chunks |

## Evaluation

32 labelled questions: 27 answerable, each tagged with the chunk(s) that should be found, and **5 deliberately unanswerable**, to test refusals.

| Metric | Meaning |
|---|---|
| Recall@4 | Share of questions where a correct chunk is in the top 4 |
| MRR | Mean reciprocal rank: 1.0 if the correct chunk is always first |
| Refusal accuracy | Refuses the unanswerable questions *and* answers the answerable ones |
| Citation validity | Every `[n]` points to a retrieved source |
| Fact coverage | The answer contains the facts it must mention |

Results in default mode (TF-IDF + extractive):

| Retrieval | Recall@4 | MRR | Refusal accuracy | Citation validity | Fact coverage |
|---|---|---|---|---|---|
| Keyword | 0.93 | 0.86 | 1.00 | 1.00 | 0.96 |
| Vector (TF-IDF) | 0.93 | 0.83 | 0.97 | 1.00 | 0.96 |
| Hybrid | 0.93 | 0.87 | 1.00 | 1.00 | 0.96 |

In default mode, "vector" search is word counting too, so it agrees with keyword search most of the time. The misses are the interesting part. *"An attacker took over an account by guessing its password"* never uses the words "brute force" or "successful logon", so word-based search can't find the right playbook. That is exactly the gap meaning-based embeddings are meant to close. Run the evals with `--embedder ollama` to measure it.

CI fails the build if hybrid recall@4 drops below 0.85 or refusal accuracy below 0.90.

## Project layout

| Path | What it does |
|---|---|
| `knowledge_base/` | The documents the assistant is allowed to use |
| `secrag/text.py` | Tokenising and light stemming (keeps codes like `T1071.004` and `5.26` whole) |
| `secrag/chunker.py` | Splits files at headings into labelled chunks |
| `secrag/bm25.py` | Keyword search |
| `secrag/embed.py` | TF-IDF vectors, Ollama embeddings, cosine similarity |
| `secrag/index.py` | Builds and caches the searchable index |
| `secrag/retrieve.py` | Keyword, vector and hybrid (RRF) search, with metadata filtering |
| `secrag/generate.py` | Extractive and Ollama answer writers |
| `secrag/answer.py` | The pipeline: refusal check, citation check, control mapping |
| `evals/` | Labelled questions and the evaluation runner |
| `tests/` | Unit tests for every step |
| `docs/HOW_IT_WORKS.md` | Plain-English explanation of every concept, with interview Q&A |

## Design decisions

- **No framework and no vector database.** About 50 chunks fit comfortably in memory, and every step stays visible and testable. At larger scale, FAISS, Chroma or pgvector would replace the in-memory index.
- **Hybrid search.** Security text is full of exact codes (event IDs, technique IDs, control numbers) that keyword search handles best, and full of paraphrase that embeddings handle best.
- **Refuse rather than guess.** In security and compliance, a confident wrong answer is worse than "I don't know".
- **Retrieval measured separately from answers.** When something fails, the evals show whether search or generation was at fault.

## Sources and licensing

- **NIST SP 800-61:** plain-English summary of a US government publication, which is in the public domain.
- **MITRE ATT&CK:** plain-English summaries of selected techniques. © The MITRE Corporation, used with attribution. See [attack.mitre.org](https://attack.mitre.org) for the authoritative versions.
- **ISO/IEC 27001:2022:** the control map contains only control numbers and titles, plus the author's own one-line summaries and links to incident-response activities. **It does not reproduce any text of the standard.** Consult the official standard for the actual requirements.
- **Playbooks:** the author's own.

## Limitations

- Default mode doesn't understand meaning, so paraphrased questions can miss.
- The refusal thresholds were tuned on the same 32 questions used for evaluation. A larger project would tune on a separate development set.
- The knowledge base is small and simplified. It's a demonstration, not an authoritative compliance source.
- Documents are trusted. Prompt injection hidden inside a document is not yet tested.

## Related project

[SOC Triage Agent](https://github.com/<your-username>/soc-triage-agent): an agent that triages security alerts. A next step is to give it a `search_knowledge_base` tool backed by Security RAG Assistant, so its verdicts come with NIST steps and ISO 27001 controls attached.
