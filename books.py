"""Fetch books, persist them atomically, and display database results."""
import argparse
import sqlite3
from common import fetch_records, text


def store_books(records, database):
    rows = []
    for book in records:
        if not isinstance(book, dict):
            raise ValueError("Each book must be an object")
        year = book.get("publication_year")
        if type(year) is not int or not 1 <= year <= 9999:
            raise ValueError("publication_year must be an integer from 1 to 9999")
        rows.append((text(book.get("title"), "title"), text(book.get("author"), "author"), year))
    with sqlite3.connect(database) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS books (
            title TEXT NOT NULL, author TEXT NOT NULL,
            publication_year INTEGER NOT NULL CHECK(publication_year BETWEEN 1 AND 9999),
            PRIMARY KEY(title, author, publication_year))""")
        connection.executemany("INSERT INTO books VALUES (?, ?, ?) ON CONFLICT DO NOTHING", rows)
        return connection.execute("SELECT title, author, publication_year FROM books ORDER BY title, author, publication_year").fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--db", default="books.db")
    args = parser.parse_args()
    try:
        rows = store_books(fetch_records(args.url), args.db)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Error: {error}\n")
    print("Title | Author | Publication year")
    for title, author, year in rows:
        print(f"{title} | {author} | {year}")
    print(f"Stored books: {len(rows)}")


if __name__ == "__main__":
    main()
