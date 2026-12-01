# Python data workflows

I built three small programs for the AccuKnox assessment: one saves books from a JSON endpoint to SQLite, one calculates student scores and draws a bar chart, and one imports users from CSV into SQLite.

## Run it

Use Python 3.10 or newer.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
python -m unittest discover -s tests -v
```

On Windows, activate the environment with `.venv\Scripts\activate`.

`demo.py` starts a temporary local HTTP server for the included JSON files, runs all three programs, and writes the chart and console output to `examples/`. The databases used by the demo are temporary. My run stored three books and three users, and calculated an average score of 85.00 across four students. All eight tests passed.

## Run each task separately

Start the sample-data server in one terminal:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory data
```

Then, in another terminal:

```sh
python books.py --url http://127.0.0.1:8000/books.json --db books.db
python scores.py --url http://127.0.0.1:8000/scores.json --output scores.png
python import_users.py data/users.csv --db users.db
```

Stop the server with Ctrl+C. The books and scores scripts also accept another HTTP or HTTPS URL through `--url`, provided its JSON has the same fields. The included files are served locally for a repeatable demonstration; I have not tested these scripts against a third-party API.

Expected book fields: `title`, `author`, and integer `publication_year`. Expected score fields: `name` and numeric `score` from 0 to 100. The CSV needs `name` and `email` headers.

## A few implementation choices

- I use a book's title, author, and publication year together as its key. Running the same import again does not add another copy.
- For users, email is the unique key. Emails are lowercased, and a later row with the same email updates the name.
- The score average gives every record equal weight. The chart shows each score and a line for the average.
- Each input is checked before a database write. SQL parameters and a single transaction keep invalid input from leaving a partial import.
- The API response must be a JSON array. Requests have a 15-second timeout and a 2 MB response limit.

The examples are small fictional datasets. For a real API, I would also account for its authentication, pagination, rate limits, and response format.

## Files

- `books.py`: fetch, store, and display books
- `scores.py`: calculate the average and save the chart
- `import_users.py`: import CSV users
- `common.py`: shared HTTP and input checks
- `data/`: sample JSON and CSV
- `tests/`: eight tests
- `examples/`: demo output


## Verified external REST API run

The sample datasets are published in this repository. I fetched them through GitHub's public Contents REST API, which returns a JSON object containing the file's base64 data. The programs decode that response and validate the resulting list. This is an external API call, though the underlying sample records are my own fixtures rather than an independent books or school service.

```sh
python books.py --url https://api.github.com/repos/Joemon24/accuknox-python-workflows/contents/data/books.json --db books.db
python scores.py --url https://api.github.com/repos/Joemon24/accuknox-python-workflows/contents/data/scores.json --output scores.png
```

Verified on December 1, 2026: 3 books stored and displayed; 4 scores averaged to 85.00; chart saved as PNG. The CSV import stored 3 sample users. The updated eight-test suite passed.
