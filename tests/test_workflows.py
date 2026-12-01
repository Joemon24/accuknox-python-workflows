import functools
import base64
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest

from books import store_books
from common import fetch_records
from import_users import import_users
from scores import process_scores, save_chart


class Workflows(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_books_roundtrip_duplicate_and_parameter_binding(self):
        record = {"title": "Robert'); DROP TABLE books;--", "author": "O'Neil", "publication_year": 2020}
        database = self.root / "books.db"
        self.assertEqual(store_books([record, record], database), [(record["title"], "O'Neil", 2020)])
        self.assertEqual(len(store_books([record], database)), 1)

    def test_invalid_book_leaves_existing_data_unchanged(self):
        database = self.root / "books.db"
        valid = {"title": "A", "author": "B", "publication_year": 2020}
        store_books([valid], database)
        with self.assertRaises(ValueError):
            store_books([dict(valid, title="C"), dict(valid, publication_year=True)], database)
        self.assertEqual(store_books([], database), [("A", "B", 2020)])

    def test_average_and_chart(self):
        rows, average = process_scores([{"name": "A", "score": 80}, {"name": "A", "score": 100}])
        self.assertEqual(average, 90)
        target = self.root / "chart.png"
        save_chart(rows, average, target)
        self.assertEqual(target.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_score_boundaries(self):
        with self.assertRaises(ValueError):
            process_scores([])
        for score in (True, "90", -1, 101, float("nan"), float("inf")):
            with self.subTest(score=score), self.assertRaises(ValueError):
                process_scores([{"name": "A", "score": score}])

    def test_csv_upsert_unicode_and_quoted_names(self):
        source = self.root / "users.csv"
        source.write_text('name,email\n"Asha, Joy",ASHA@example.com\n陈,chen@example.com\n', encoding="utf-8")
        database = self.root / "users.db"
        self.assertEqual(len(import_users(source, database)), 2)
        source.write_text("name,email\nUpdated,asha@example.com\n", encoding="utf-8")
        self.assertEqual(import_users(source, database)[0], ("Updated", "asha@example.com"))

    def test_csv_invalid_batch_does_not_insert(self):
        source = self.root / "users.csv"
        database = self.root / "users.db"
        source.write_text("name,email\nOriginal,first@example.com\n", encoding="utf-8")
        import_users(source, database)
        source.write_text("name,email\nValid,valid@example.com\nBad,invalid\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            import_users(source, database)
        with sqlite3.connect(database) as connection:
            self.assertEqual(connection.execute("SELECT count(*) FROM users").fetchone()[0], 1)

    def test_csv_missing_headers(self):
        source = self.root / "bad.csv"
        source.write_text("name\nA\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            import_users(source, self.root / "users.db")

    def test_real_http_json_and_bad_payloads(self):
        (self.root / "good.json").write_text('[{"name":"A","score":80}]')
        (self.root / "bad.json").write_text('{"students":[]}')
        (self.root / "broken.json").write_text('broken')
        wrapped = {"encoding": "base64", "content": base64.b64encode(b'[{"name":"B","score":90}]').decode()}
        (self.root / "wrapped.json").write_text(json.dumps(wrapped))
        handler = functools.partial(SimpleHTTPRequestHandler, directory=str(self.root))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            self.assertEqual(process_scores(fetch_records(base + "/good.json"))[1], 80)
            self.assertEqual(process_scores(fetch_records(base + "/wrapped.json"))[1], 90)
            for path in ("/bad.json", "/broken.json"):
                with self.assertRaises(ValueError):
                    fetch_records(base + path)
            with self.assertRaises(OSError):
                fetch_records(base + "/missing.json")
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
