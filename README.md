# rag-golden-qa-builder

Schema-validated builder and linter for versioned retrieval benchmark datasets in JSONL.
Written in Python for RAG pipelines and local search, it runs locally and its test suite is fully testable offline.

## Problem

Hand-edited golden sets drift: duplicate IDs, empty answers, missing doc IDs. This builder validates structure, normalizes records, and stamps dataset versions.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Validate a dataset:

```bash
rag-golden-qa-builder validate gold.jsonl --json --fail-on-issues
```

3. Build a normalized dataset:

```bash
rag-golden-qa-builder build raw.json --output gold.jsonl --dataset-version 2
```

## Architecture

Records require unique string `id`, non-empty question/answer, and non-empty string `doc_ids`. Validation reports line-numbered issues; building trims text and defaults `dataset_version`.

## Usage

```python
from rag_golden_qa_builder import validate_lines

report = validate_lines(open("gold.jsonl").read().splitlines())
print(report.valid, report.count)
```

CLI commands: `validate FILE [--json] [--fail-on-issues]` and `build INPUT --output PATH [--dataset-version VERSION]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
