# Security RAG Assistant

*Incident response and ISO 27001, with cited answers.*

An AI assistant that answers security questions the way a well-prepared SOC analyst would: it looks up the team's playbooks and reference material first, answers **only from what it found**, **cites every source**, and lists the **ISO/IEC 27001:2022 controls** that apply. If the answer isn't in its knowledge base, it says so instead of guessing.

**No API key needed.** It runs out of the box, or with real AI models running locally through [Ollama](https://ollama.com).

![Security RAG Assistant architecture](docs/images/architecture.png)

## Example

```
$ python -m secrag "An attacker logged in successfully after a brute force attack on a service account. What should we do, and which ISO 27001 controls apply?"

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

```
$ python -m secrag "What is our annual cybersecurity budget?"

That's not in my sources.
```

## Quick start

Requires Python 3.10+.

```bash
git clone https://github.com/<your-username>/security-rag-assistant.git
cd security-rag-assistant
pip install -r requirements.txt

python -m secrag "How do I handle a phishing email reported by a user?"
```

Add `--show-chunks` to see which sources were found and how they were ranked.

### With real local AI models (still no API key)

```bash
curl -fsSL https://ollama.com/install.sh | sh     # Linux / WSL; macOS: download from ollama.com
ollama pull nomic-embed-text                       # understands meaning, for search
ollama pull llama3.1:8b                            # writes the answer

python -m secrag "How can we stop malware from talking to its controller?" --embedder ollama --llm ollama
```

## How it works

1. **Knowledge base:** NIST incident-response guidance, MITRE ATT&CK techniques, SOC playbooks and an ISO 27001 control map, stored as simple text files.
2. **Chunking:** the documents are split into small, single-topic pieces, each labelled with its source.
3. **Search:** each question is matched two ways. **Keyword search** finds exact terms like `4624`, `T1110` or `5.26`, and **vector search** finds text with similar meaning. The best results from both are combined (**hybrid search**).
4. **Safety check:** if nothing relevant is found, it replies *"That's not in my sources"* rather than guessing.
5. **Answer:** written only from the sources found, with every fact cited as `[1]`, `[2]`.
6. **Citation check:** any citation pointing to a source that wasn't actually found is flagged.
7. **Control mapping:** a second search of the ISO 27001 control map lists the controls related to the answer.

## Skills demonstrated

- **AI:** retrieval-augmented generation (RAG), hybrid search (BM25 keyword search + vector embeddings), local LLMs with Ollama, prompt design, hallucination prevention with source citations
- **Security:** incident response (NIST SP 800-61), MITRE ATT&CK, ISO/IEC 27001:2022 Annex A controls, SOC triage playbooks, Windows security event IDs
- **Engineering:** Python, unit testing with pytest, CI with GitHub Actions

## Project structure

| Path | What it does |
|---|---|
| `knowledge_base/` | The documents the assistant is allowed to use |
| `secrag/chunker.py` | Splits documents into labelled pieces |
| `secrag/bm25.py` | Keyword search |
| `secrag/embed.py` | Vector search (meaning) |
| `secrag/retrieve.py` | Combines both searches (hybrid) |
| `secrag/generate.py` | Writes the answer with citations |
| `secrag/answer.py` | Safety check, citation check and ISO control mapping |
| `tests/` | Unit tests for each step |
| `docs/HOW_IT_WORKS.md` | Plain-English explanation of every concept |

Run the tests with `python -m pytest -q`.

## Sources

- **NIST SP 800-61:** plain-English summary of a public-domain US government publication.
- **MITRE ATT&CK:** summaries of selected techniques. © The MITRE Corporation, used with attribution ([attack.mitre.org](https://attack.mitre.org)).
- **ISO/IEC 27001:2022:** control numbers and titles with the author's own one-line summaries. **No text from the standard is reproduced**; consult the official standard for the actual requirements.
- **Playbooks:** the author's own.

## Related project

[SOC Triage Agent](https://github.com/<your-username>/soc-triage-agent): an AI agent that investigates security alerts and returns a verdict. A planned next step is to connect the two, so each verdict comes with the relevant playbook steps and ISO 27001 controls.
