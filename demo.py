"""Run all three command-line workflows against a temporary local HTTP server."""
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading


def main():
    root = Path(__file__).resolve().parent
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(root / "data"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    examples = root / "examples"
    examples.mkdir(exist_ok=True)
    try:
        with tempfile.TemporaryDirectory() as temporary:
            commands = [
                ["books.py", "--url", base + "/books.json", "--db", temporary + "/books.db"],
                ["scores.py", "--url", base + "/scores.json", "--output", "examples/scores.png"],
                ["import_users.py", "data/users.csv", "--db", temporary + "/users.db"],
            ]
            outputs = []
            for command in commands:
                result = subprocess.run([sys.executable, *command], cwd=root,
                                        capture_output=True, text=True, check=True,
                                        env=os.environ.copy())
                outputs.append(command[0] + "\n" + result.stdout)
            report = "\n".join(outputs)
            (examples / "demo-output.txt").write_text(report, encoding="utf-8")
            print(report)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == "__main__":
    main()
