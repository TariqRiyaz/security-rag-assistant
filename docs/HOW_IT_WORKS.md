# How Security RAG Assistant works, in plain English

## The one-picture version: a new analyst and the team binder

A new analyst starts their first SOC shift. They're smart, but they don't know how *this* team does things. On the desk is the **team binder**: playbooks, procedures and the ISO 27001 control list.

A question comes in: *"An attacker logged in after a brute force. What do we do?"*

- A **bad** new analyst answers from memory and sounds confident even when wrong. That is an LLM on its own, and the confident guessing is called **hallucination**.
- A **good** new analyst flips to the matching pages, lays the best 4 on the desk, answers using only those pages ("page 1 says disable the account"), and says *"it's not in the binder"* when it isn't.

**That is RAG.** The LLM is the new analyst, `knowledge_base/` is the binder, and the code builds in the good analyst's habits.

## The steps, and where they live in the code

### 1. The binder: `knowledge_base/`
Four markdown files: the NIST incident-response lifecycle, ATT&CK techniques, SOC playbooks and an ISO 27001 control map. The assistant knows nothing else. To teach it something new, edit a file. Nothing needs retraining.

### 2. Cutting it into index cards: `secrag/chunker.py`
Each file is split at its `## ` headings, so every chunk is about one thing. Each chunk gets a label:

```
id: playbooks:brute-force-successful-logon
source: playbooks.md
section: Brute force: successful logon
framework: SOC playbook
text: If an attacker logged in successfully after a brute force, treat the account as compromised. ...
```

If a section were longer than 220 words, it would be split again with a 30-word **overlap**, like overlapping photos in a panorama, so no idea is cut in half.

### 3. Making the cards findable: `bm25.py`, `embed.py`, `index.py`

**Keyword search (BM25) works like Ctrl+F, but smarter.** Rare words count more: matching "4624" means far more than matching "account". Long chunks don't win just by being long. It's great for exact codes, but useless for different wording.

**Vector search works like shelving by meaning.** Picture a supermarket, where similar things sit together. Each chunk gets a shelf location, which is a list of numbers called a **vector** or **embedding**. Texts that mean similar things get nearby locations. The question gets a location too, and we grab the chunks nearest to it.

"Near" is measured with **cosine similarity**: 1.0 means pointing the same way, 0 means unrelated. A toy example with 3 numbers (how much each text is about accounts, networks or malware):

| Text | accounts | networks | malware | similarity to the question |
|---|---|---|---|---|
| Question: "attacker logged into a service account" | 0.8 | 0.2 | 0.1 | |
| "Disable compromised accounts" | 0.9 | 0.1 | 0.1 | **0.99** |
| "Block malicious IPs at the firewall" | 0.2 | 0.9 | 0.1 | 0.45 |
| "Isolate hosts infected with malware" | 0.1 | 0.3 | 0.9 | 0.29 |

Real embeddings have 768 numbers, and the model decides what they mean. The idea is the same.

**There are two ways to make vectors here:**
- **TF-IDF (default)** counts words, weighted by how rare they are. It needs no install, but it only matches shared words, so it is a stand-in for real embeddings.
- **Ollama `nomic-embed-text`** produces real embeddings that match meaning. They're cached in `.cache/`.

### 4. Hybrid search: `secrag/retrieve.py`
Both searches run, and their rankings are merged with **reciprocal rank fusion (RRF)**. Each chunk scores `1 / (60 + rank)` in each list, and the scores are added:

| Chunk | Keyword rank | Vector rank | RRF score |
|---|---|---|---|
| Brute-force playbook | 2 | 1 | 1/62 + 1/61 = 0.0325 |
| ISO 5.26 | 1 | 3 | 1/61 + 1/63 = 0.0323 |
| NIST containment | not found | 2 | 1/62 = 0.0161 |

Agreement wins. Ranks are used instead of raw scores because the two methods score on different scales. The top 4 chunks are kept: this is "top-k" with k = 4.

`retrieve()` also accepts a **metadata filter**, for example "ISO control map only", which is used in step 7.

### 5. The refusal check: `secrag/answer.py`
Before writing anything, the assistant checks that it found something relevant:
- the best chunk's vector similarity must be at least 0.15, and
- in TF-IDF mode, at least 45% of the question's important words must appear in the retrieved chunks.

If either check fails, the answer is *"That's not in my sources."* Real embeddings judge meaning, so in Ollama mode only the similarity check is used, with its own threshold.

### 6. Writing the answer: `secrag/generate.py`
- **Extractive (default).** Takes the best-matching sentence from the top chunk plus the next two, so a playbook's steps stay together. It adds a sentence from another chunk only if that sentence matches almost as well. Every sentence is tagged with its source number. No AI is involved.
- **Ollama.** The model receives the numbered chunks with strict rules: answer only from these, cite every claim, and say "That's not in my sources" if the answer isn't there.

### 7. Checking the answer and mapping controls: `secrag/answer.py`
- **Citation check.** Every `[n]` must point to a chunk that was actually retrieved. If the model writes `[9]` when only 7 sources exist, it is flagged as a hallucinated source.
- **Control mapping.** A second search, filtered to ISO controls only. The query is the question plus the best chunk's text, so the search also benefits from what was just found. This technique is called **query expansion**. The matching controls are listed as "Related ISO 27001 controls".

## Evals: the pop quiz with an answer key

`evals/questions.json` holds 32 questions. Each answerable question lists the chunk(s) that should be found. Five questions are deliberately unanswerable, such as "What is our annual cybersecurity budget?".

A worked example of the retrieval metrics, using three questions:

| Question | Rank of the right chunk | In top 4? | Reciprocal rank |
|---|---|---|---|
| Q1 | 1st | yes | 1.00 |
| Q2 | 3rd | yes | 0.33 |
| Q3 | not found | no | 0 |

- **Recall@4** = 2/3 = **0.67**
- **MRR** = (1 + 0.33 + 0) / 3 = **0.44**

The answer metrics are:
- **refusal accuracy:** refuses the trick questions *and* answers the real ones
- **citation validity:** every citation points to a retrieved source
- **fact coverage:** the answer contains the required facts

Every eval run compares keyword, vector and hybrid search side by side. Retrieval is measured **separately** from answers, so when something goes wrong you know which part failed.

## Tests vs evals

| | `tests/` | `evals/` |
|---|---|---|
| Question answered | Does each piece of code work? | Is the assistant any good? |
| Example | "RRF gives 1/62 + 1/61 for ranks 2 and 1" | "Hybrid recall@4 is 0.93" |
| Result | Pass or fail | Scores |

## Cheat sheet

| Term | Plain meaning | One-line answer |
|---|---|---|
| RAG | Open-book exam for AI | Retrieve relevant documents, then answer only from them, with citations. |
| Knowledge base | The binder | The documents the assistant is allowed to use. Also called a corpus. |
| Chunking | Cutting into index cards | Small, single-topic pieces, so search can find exactly the part needed. |
| Embedding / vector | Shelf location by meaning | Numbers that represent meaning: similar meaning, similar numbers. |
| Cosine similarity | How close two shelf locations are | 1.0 = same direction, 0 = unrelated. |
| BM25 | Ctrl+F, but smarter | Exact keyword matching where rare words count more. |
| Hybrid search + RRF | Use both, merge the rankings | Keyword catches codes, vectors catch meaning, together they miss less. |
| Top-k | How many cards to pull | The top 4 chunks are passed on. |
| Metadata filter | Search one section of the binder | Restrict search by label, e.g. ISO controls only. |
| Query expansion | Add context to the search | Search with the question plus what you already found. |
| Hallucination | Confident guessing | Prevented by answering only from sources, checking citations and refusing when search is weak. |
| Recall@k / MRR | Did search find it, and how high? | Retrieval quality, measured separately from answer quality. |

## Interview questions and answers

**Why RAG instead of fine-tuning?**
RAG is cheaper, updates instantly (edit a file, re-index) and can cite sources. Fine-tuning changes how a model behaves; it isn't a reliable way to make it remember facts you need to trace.

**What is an embedding?**
A list of numbers that represents what a piece of text means. Texts with similar meaning get similar numbers, so you can search by meaning instead of exact words.

**Why hybrid search?**
Security text has exact codes like 4624, T1110 and 5.26, which keyword search handles best. It also has lots of paraphrase, which embeddings handle best. Each covers the other's blind spot. One subtle example: to an embedding model, 4624 and 4625 look almost identical, but one means success and the other failure.

**Why reciprocal rank fusion and not just adding the scores?**
BM25 scores and cosine similarities are on completely different scales. Ranks are comparable, and RRF rewards chunks that both methods agree on.

**How do you stop it making things up?**
Four layers:
1. It only sees the retrieved chunks.
2. It must cite them.
3. Every citation is checked.
4. If retrieval is weak, it refuses before generating anything.

**How did you pick the refusal threshold?**
By looking at the similarity and word-coverage scores on the eval questions, including the unanswerable ones, and choosing values that separate them. The honest caveat is that I tuned on the same questions I evaluate on. A bigger project would use a separate development set.

**How do you choose chunk size?**
Start at natural boundaries like headings, then test against the evals. Too big brings in noise and wastes the model's attention. Too small loses context.

**Why no vector database?**
About 50 chunks fit in memory and search in milliseconds. A vector database such as FAISS, Chroma or pgvector earns its place at thousands or millions of chunks, or when many users share the index.

**What does default mode actually prove?**
That the whole pipeline works: chunking, both search methods, fusion, refusal, citations, control mapping and evals. It does that with no dependencies, so CI can run it. It does not understand meaning; the eval misses on paraphrased questions show exactly that, and Ollama mode is the fix.

**What are the security risks of RAG?**
- **Prompt injection inside documents.** A poisoned document could contain instructions. The prompt tells the model to treat sources as reference material, not instructions, but that alone is a weak defence.
- **Data leakage.** The assistant could show someone a document they shouldn't see. The fix is to filter retrieval by the user's access rights, so it only searches what that user is allowed to read. That's least privilege, and ISO 27001 control 5.15 Access control.

**Why didn't you put the ISO 27001 standard itself in the knowledge base?**
It's copyrighted and licensed, so republishing its text in a public repo isn't allowed. The control map uses only control numbers and titles, plus my own plain-English summaries. That also shows I understand the controls rather than just pasting them.

**What would you do next?**
- Run the evals with real embeddings and compare.
- Grow the question set and tune on a separate development set.
- Add an LLM-as-judge to check that every sentence is supported by its citation.
- Test prompt injection hidden inside documents.
- Connect it to the SOC Triage Agent as a tool.
