# Python data workflows

Three small command-line programs for the AccuKnox assessment. Python 3.10+.

## Setup

Open a terminal in this folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows activation: `.venv\Scripts\activate`.

Quick demonstration: `python demo.py` runs all three scripts using a temporary
local HTTP server and saves the chart and console results under `examples/`.
Temporary demonstration databases are cleaned up after the run.

## Reproducible API demo

The assignment supplies no API endpoints. The included synthetic datasets can
be served over HTTP for a reproducible demonstration. This is a local HTTP JSON
fixture server, not an independently hosted third-party REST service.

In terminal 1, from this folder:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory data
```

In terminal 2, activate the environment and run:

```sh
python books.py --url http://127.0.0.1:8000/books.json --db books.db
python scores.py --url http://127.0.0.1:8000/scores.json --output scores.png
python import_users.py data/users.csv --db users.db
python -m unittest discover -s tests -v
```

Expected: 3 stored books, average score **85.00**, a `scores.png` chart, and
3 stored users. Repeating the import does not create duplicates.
Stop the server with Ctrl+C when finished.

## External API usage

Both API programs accept an externally hosted HTTP(S) endpoint through `--url`.
For the submitted demo, host the supplied JSON files publicly (for example, in
your public GitHub repository), and use the actual raw file URLs. These are
static HTTP JSON endpoints rather than a dynamic API. If using a third-party
REST API, select one with the contracts below or adapt its response explicitly.
No external API call has been claimed as tested unless recorded in your results.

Books response:

```json
[{"title":"Frankenstein","author":"Mary Shelley","publication_year":1818}]
```

Scores response:

```json
[{"name":"Asha","score":80},{"name":"Ben","score":90}]
```

## Design and assumptions

- Books: title and author are required strings; year is an integer 1–9999.
  The tuple (title, author, publication_year) identifies a book. Identical
  records are ignored on repeat runs; differing editions remain separate.
- Scores: one equally weighted test score per input record, on a 0–100 scale.
  Duplicate names are allowed and charted separately. All scores must be
  finite numbers; booleans and empty datasets are rejected.
- CSV: UTF-8 (optional BOM), with `name` and `email` headers. Extra named
  columns are ignored. Email is lowercased and is the unique key; the last
  record for an email updates its name. The simple email check verifies shape,
  not whether a mailbox exists. Input should contain fictional/demo users only.
- Each import validates all input before writing. Inserts use bound parameters
  and one transaction. Invalid batches do not partially import.
- API requests have a 15-second socket timeout and a 2 MB response limit.
  JSON must be a top-level array. HTTP failures are reported; no fallback data
  is silently substituted. HTTPS uses Python's default certificate validation.
- Small datasets are processed in memory. This is a batch exercise, not a
  production ingestion service; retries, authentication, pagination, and
  provider-specific mappings would be added for a real deployment.
- SQLite schemas are created automatically; existing incompatible schemas
  should use a fresh database file. Parent folders for database paths must exist.
- The chart uses a noninteractive backend so it works without a desktop.

## Files

| File | Purpose |
|---|---|
| `books.py` | Fetch, validate, store, query, display books |
| `scores.py` | Fetch, validate, average, save bar chart |
| `import_users.py` | CSV validation and SQLite upsert |
| `common.py` | Shared HTTP retrieval and text validation |
| `data/` | Small reproducible fictional inputs |
| `tests/test_workflows.py` | HTTP, persistence, chart, and invalid-input tests |
| `examples/` | Recorded demonstration output and chart |

## Authorship

Prepared with ChatGPT/Codex assistance. Review and understand every function
before presenting this work. Do not describe generated code as independently
written. Confirm the employer's AI-assistance permission before submission.

See `SUBMISSION.md` for the remaining assessment requirements.
