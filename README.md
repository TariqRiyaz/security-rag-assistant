# Security RAG Assistant

*Incident response and ISO 27001, with cited answers.*

An AI assistant that answers incident-response questions **only from a curated knowledge base**, cites the source of every answer, and lists the related **ISO/IEC 27001:2022 controls**. If the answer isn't in its sources, it says so instead of guessing.

**No API key needed.** It runs out of the box, or with real AI models on your own machine through [Ollama](https://ollama.com).

![Security RAG Assistant architecture](docs/images/architecture.png)

## Impact

- **Answered incident-response questions from trusted sources only**, as measured by **the correct source ranked in the top 4 results for 25 of 27 answerable test questions (93%)**. I did this by splitting 4 curated documents into 48 labelled chunks and combining keyword search with semantic (meaning-based) search.
- **Stopped the assistant from guessing**, as measured by **32 of 32 correct answer-or-decline decisions**: all 5 out-of-scope questions were declined with "not in my sources", and none of the 27 answerable questions were wrongly refused. I did this by adding a relevance check before answering and validating every citation afterwards.
- **Connected incident response to compliance**, as measured by **answers automatically mapped to related controls from a 22-control ISO/IEC 27001:2022 map**. I did this by running a second search restricted to the control map.
- **Made search decisions based on evidence**, as measured by **keyword, semantic and hybrid search compared on the same 32 questions on every run**, backed by **18 unit tests in CI**. I did this by building an evaluation runner that tests retrieval separately from answers.

*The numbers above come from the default, no-install mode, which uses word-based search.*

## The problem I set out to solve

In security and compliance, an answer is only useful if you can show where it came from. A general AI chatbot:
- doesn't know your team's playbooks
- can invent control numbers
- can't cite sources

I wanted an assistant that behaves like a careful analyst with the team binder: it looks things up first, answers only from what it found, and says "I don't know" when it should.

## How I designed it

1. **I chose RAG instead of training a model.** Retrieval-augmented generation looks up documents first and answers from them. Training a model on the documents would be slower and more expensive, couldn't cite sources, and would go stale. With RAG, updating the knowledge is just editing a file.
2. **I built my own knowledge base and respected copyright.**
   - NIST SP 800-61 incident-response guidance, summarised
   - MITRE ATT&CK techniques, with attribution
   - my own SOC playbooks
   - an ISO/IEC 27001:2022 control map

   The standard itself is copyrighted, so the control map uses only control numbers and titles, plus my own one-line summaries.
3. **I split documents at their headings and labelled every chunk.** Each chunk covers one topic and records its file, section and framework. The labels are what make precise citations possible, and they also allow a search filtered to ISO controls only.
4. **I used two kinds of search, because security text needs both.**
   - **Keyword search** finds exact terms like `4624`, `T1110` or `5.26`.
   - **Semantic search** finds text with similar meaning even when the words differ.

   The results are combined, and the best 4 chunks are kept.
5. **I made it refuse rather than guess.** If nothing relevant is found, it replies *"That's not in my sources"* before writing anything. After writing, every citation is checked against the sources actually found.
6. **I measured retrieval separately from answers.** I wrote 32 test questions with the correct source noted for each, including 5 deliberate trick questions. The two misses were both reworded questions, such as "took over an account by guessing its password", which never says "brute force". That result is exactly why the project has a semantic mode.
7. **I kept it free to run.** The default mode needs no install, so CI can test it. Ollama mode uses a real embedding model and a local LLM for meaning-based search and written answers.

**Trade-offs I accepted:**
- The knowledge base is small and simplified.
- The refusal limits were tuned on the same 32 questions used for testing.
- Prompt injection hidden inside documents isn't tested yet.

## My contribution

This is a solo project. I:
- wrote and curated the knowledge base: incident-response summary, ATT&CK techniques, playbooks and the ISO 27001 control map
- designed and built the pipeline: chunking, keyword search, semantic search, merging the results, answer generation, the refusal check, the citation check and control mapping (`secrag/`)
- added the Ollama integration for embeddings and answers, with caching
- wrote the 32-question test set, the evaluation runner, 18 unit tests and the GitHub Actions workflow
- wrote the documentation and drew the architecture diagram

## Example

```
$ python -m secrag "An attacker logged in successfully after a brute force attack on a service account. What should we do, and which ISO 27001 controls apply?"

If an attacker logged in successfully after a brute force, treat the account as compromised. [1]
Disable the account, reset its password and revoke any active sessions. [1] Block the source IP. [1]

Related ISO 27001 controls:
  - 5.16 Identity management [4]
  - 5.26 Response to information security incidents [5]
```

```
$ python -m secrag "What is our annual cybersecurity budget?"

That's not in my sources.
```

## Quick start

Requires Python 3.10+.

```bash
git clone https://github.com/TariqRiyaz/security-rag-assistant.git
cd security-rag-assistant
pip install -r requirements.txt

python -m secrag "How do I handle a phishing email reported by a user?"
python -m evals.run_evals
python -m pytest -q
```

With real local models (still no API key):

```bash
ollama pull nomic-embed-text && ollama pull llama3.1:8b
python -m secrag "How can we stop malware from talking to its controller?" --embedder ollama --llm ollama
```

## Project layout

| Path | What it does |
|---|---|
| `knowledge_base/` | The documents the assistant is allowed to use |
| `secrag/chunker.py` | Splits documents into labelled chunks |
| `secrag/bm25.py`, `secrag/embed.py` | Keyword search and semantic search |
| `secrag/retrieve.py` | Combines both searches |
| `secrag/answer.py` | Refusal check, citation check and ISO control mapping |
| `evals/` | The 32 test questions and the evaluation runner |
| `docs/HOW_IT_WORKS.md` | Plain-English explanation of every part |

## Sources

- **NIST SP 800-61:** a summary of a public-domain US government publication.
- **MITRE ATT&CK:** © The MITRE Corporation, used with attribution ([attack.mitre.org](https://attack.mitre.org)).
- **ISO/IEC 27001:2022:** control numbers and titles with my own summaries. No text from the standard is reproduced.

## Next steps

- Report results with real embeddings, and grow the test set with a separate tuning set
- Store the search index in a vector database
- Test prompt injection hidden inside documents
- Connect it to my [SOC Triage Agent](https://github.com/TariqRiyaz/soc-triage-agent) as a knowledge-base tool
