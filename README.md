# Security RAG Assistant

[![CI](https://github.com/TariqRiyaz/security-rag-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/TariqRiyaz/security-rag-assistant/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An explainable **retrieval-augmented generation (RAG)** security assistant for incident response and ISO/IEC 27001:2022 control mapping. It searches a versioned security knowledge base, answers only from retrieved evidence, cites the source chunks used, and refuses questions that are outside its sources.

![Security RAG Assistant architecture](docs/images/architecture.png)

## Project highlights

- **Hybrid information retrieval:** BM25 keyword search for exact identifiers such as Windows Event IDs, MITRE ATT&CK technique IDs, and ISO control numbers, combined with TF-IDF vector similarity through reciprocal rank fusion.
- **Grounded answer generation:** extractive answers by default, with optional local Ollama models; no hosted API key is required.
- **Security guardrails:** similarity and word-coverage refusal thresholds, source-constrained answers, citation validation, and separate ISO 27001 control mapping.
- **Security domain coverage:** NIST incident response, MITRE ATT&CK techniques, SOC playbooks, Windows security event IDs, and ISO/IEC 27001:2022 Annex A controls.
- **Evaluation and quality engineering:** 18 automated unit tests, 32 labelled evaluation questions, retrieval recall/MRR metrics, refusal accuracy, citation validity, fact coverage, and GitHub Actions CI.

## Resume-ready summary

Built a Python RAG assistant for SOC incident response that combines BM25 and TF-IDF retrieval with reciprocal rank fusion, generates source-cited answers, maps findings to ISO/IEC 27001:2022 controls, and refuses unsupported questions. Added automated unit tests, labelled retrieval evaluations, citation validation, refusal guardrails, and GitHub Actions CI.

## Example

```text
$ python -m secrag "An attacker logged in successfully after a brute force attack on a service account. What should we do, and which ISO 27001 controls apply?"

If an attacker logged in successfully after a brute force, treat the account as compromised. [1]
Disable the account, reset its password and revoke any active sessions. [1] Block the source IP. [1]

Related ISO 27001 controls:
  - 5.16 Identity management [4]
  - 5.26 Response to information security incidents [5]
  - 8.2 Privileged access rights [6]

Sources:
  [1] playbooks.md - Brute force: successful logon
```

When the knowledge base does not contain an answer, the assistant refuses instead of guessing:

```text
$ python -m secrag "What is our annual cybersecurity budget?"

That's not in my sources.
```

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/TariqRiyaz/security-rag-assistant.git
cd security-rag-assistant
python -m venv .venv

# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m secrag "How do I handle a phishing email reported by a user?"
```

Show the retrieved chunks and ranking details with `--show-chunks`:

```bash
python -m secrag "How can we stop malware from talking to its controller?" --show-chunks
```

### Optional local AI models with Ollama

The default TF-IDF embedder and extractive generator run locally without an API key. For semantic embeddings and generative answers, install [Ollama](https://ollama.com) and pull the models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.1:8b
python -m secrag "How can we stop malware from talking to its controller?" --embedder ollama --llm ollama
```

## Testing and evaluation

Run the unit tests:

```bash
python -m pytest -q
```

Run the retrieval and answer evaluation suite:

```bash
python -m evals.run_evals
```

The evaluation suite compares keyword, vector, and hybrid retrieval using recall@k and mean reciprocal rank (MRR). It also checks refusal accuracy, citation validity, and required-fact coverage. GitHub Actions runs the tests and enforces hybrid retrieval/refusal thresholds on every push and pull request.

## How it works

1. **Knowledge base:** four Markdown sources are loaded from `knowledge_base/`.
2. **Chunking:** each source is split at headings into labelled, single-topic chunks.
3. **Indexing:** chunks are added to a BM25 keyword index and a TF-IDF vector index; optional Ollama embeddings are cached locally.
4. **Hybrid retrieval:** keyword and vector rankings are merged using reciprocal rank fusion, and the top four chunks are retained.
5. **Refusal check:** similarity and important-word coverage thresholds prevent unsupported answers.
6. **Answer generation:** the extractive generator uses only retrieved chunks and attaches numbered citations; Ollama is optional.
7. **Validation:** citations are checked against retrieved sources, then a filtered ISO-only search maps related controls.

## Project structure

| Path | Purpose |
|---|---|
| `secrag/chunker.py` | Splits source documents into labelled chunks |
| `secrag/bm25.py` | BM25 keyword retrieval |
| `secrag/embed.py` | TF-IDF and optional Ollama embeddings |
| `secrag/index.py` | Knowledge-base indexing |
| `secrag/retrieve.py` | Keyword, vector, and hybrid retrieval |
| `secrag/generate.py` | Extractive and optional Ollama answer generation |
| `secrag/answer.py` | Refusal, citation, and ISO control checks |
| `knowledge_base/` | NIST, MITRE ATT&CK, SOC, and ISO reference material |
| `evals/` | Labelled evaluation questions and regression runner |
| `tests/` | Automated unit tests |
| `.github/workflows/ci.yml` | GitHub Actions test and evaluation workflow |
| `docs/HOW_IT_WORKS.md` | Plain-English technical walkthrough |

## Security and responsible use

This is an educational and reference implementation, not a replacement for an organisation's incident-response plan, legal advice, security monitoring, or certified ISO/IEC 27001 audit guidance. Validate recommendations against your environment and approved procedures before taking action. Do not place confidential incident data into the repository or into an external model.

See [SECURITY.md](SECURITY.md) for vulnerability reporting and [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## Sources and attribution

- **NIST SP 800-61:** plain-English summary of a public-domain US government publication.
- **MITRE ATT&CK:** summaries of selected techniques. © The MITRE Corporation, used with attribution ([attack.mitre.org](https://attack.mitre.org)).
- **ISO/IEC 27001:2022:** control numbers and original one-line summaries. No text from the standard is reproduced; consult the official standard for its requirements.
- **SOC playbooks:** original project content.

## License

The source code and original project content are available under the [MIT License](LICENSE). Third-party references remain subject to their respective terms and attributions.

## Related project

[SOC Triage Agent](https://github.com/TariqRiyaz/soc-triage-agent) is a related security automation project. A future integration could connect alert verdicts to playbook steps and ISO 27001 controls.
