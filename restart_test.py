"""Check a real Rails process restart and inspect its SQLite file from the host."""

import http.cookiejar
import json
import os
import secrets
import socket
import sqlite3
import subprocess
import tempfile
import urllib.request
from contextlib import closing
from pathlib import Path

client = urllib.request.build_opener(
    urllib.request.ProxyHandler({}),
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),
)


def request(addr, path, body=None):
    req = urllib.request.Request(
        "http://" + addr + path,
        data=json.dumps(body).encode() if body else None,
        headers={"Content-Type": "application/json"},
    )
    with client.open(req, timeout=30) as response:
        return json.load(response)


def check_restart(directory):
    env = dict(os.environ, SECRET_KEY_BASE=secrets.token_hex(64))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        addr = f"127.0.0.1:{listener.getsockname()[1]}"
    for visits in (1, 2):
        with subprocess.Popen(
            ["bin/serve", "-addr", addr, "-data-dir", directory, "rails"],
            env=env,
            stderr=subprocess.PIPE,
        ) as server:
            try:
                line = server.stderr.readline()
                if b"listening" not in line:
                    raise RuntimeError(line)
                if visits == 1:
                    product = request(addr, "/products", {"product": {"name": "Tea"}})
                    assert product["id"] == 1
                product = request(addr, "/products/1")
                assert product["name"] == "Tea"
                session = request(addr, "/visits")
                assert session["visits"] == visits
            finally:
                server.terminate()
                server.wait(timeout=10)
        url = (Path(directory) / "production.sqlite3").as_uri() + "?mode=ro"
        with closing(sqlite3.connect(url, uri=True)) as db:
            assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert db.execute("SELECT name FROM products").fetchall() == [("Tea",)]
        print(f"Process {server.pid}, visits {visits}, database OK", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as store:
        check_restart(store)
