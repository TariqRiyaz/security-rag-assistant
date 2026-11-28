# Contributing

Thank you for helping improve Security RAG Assistant.

## Development setup

1. Create and activate a Python 3.10+ virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Run `python -m pytest -q`.
4. Run `python -m evals.run_evals` before submitting retrieval or answer changes.

## Pull requests

- Explain the problem and the proposed change.
- Add or update tests and evaluation questions when behaviour changes.
- Keep answers grounded in the knowledge base and preserve source attribution.
- Do not commit credentials, private incident data, generated caches, or model artefacts.
- Confirm that the GitHub Actions checks pass.

## Commit messages

Use short, imperative messages such as `Add citation validation test` or `Improve hybrid retrieval ranking`.
