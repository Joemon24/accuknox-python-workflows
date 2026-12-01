"""Validate a complete CSV before importing users in one transaction."""
import argparse
import csv
import re
import sqlite3
from common import text


def import_users(csv_path, database):
    rows = []
    with open(csv_path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or not {"name", "email"}.issubset(reader.fieldnames):
            raise ValueError("CSV requires name and email headers")
        for line, row in enumerate(reader, 2):
            try:
                if None in row:
                    raise ValueError("Too many CSV columns")
                name = text(row.get("name"), "name")
                email = text(row.get("email"), "email").lower()
                if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
                    raise ValueError("Invalid email format")
                rows.append((name, email))
            except ValueError as error:
                raise ValueError(f"CSV line {line}: {error}") from error
    with sqlite3.connect(database) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)""")
        connection.executemany("""INSERT INTO users(name, email) VALUES (?, ?)
            ON CONFLICT(email) DO UPDATE SET name=excluded.name""", rows)
        return connection.execute("SELECT name, email FROM users ORDER BY email").fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    parser.add_argument("--db", default="users.db")
    args = parser.parse_args()
    try:
        rows = import_users(args.csv_path, args.db)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Error: {error}\n")
    for name, email in rows:
        print(f"{name} | {email}")
    print(f"Stored users: {len(rows)}")


if __name__ == "__main__":
    main()
