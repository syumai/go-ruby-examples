"""Run the complete upstream Minitest suite, then exercise a live loopback server."""

import http.client
import json
import re
import subprocess
import tempfile
from pathlib import Path

report = Path("results/rails-url-shortener.txt")
guest = Path(".cache/oss-guest")
tests = sorted(
    "/" + p.relative_to(guest).as_posix()
    for p in (guest / "url/test").rglob("*_test.rb")
)
suite = subprocess.run(
    ["../go-ruby/bin/gruby", "-root", str(guest), "-e", 'load "/host/test.rb"'],
    capture_output=True,
    text=True,
    timeout=180,
    check=False,
)
print(suite.stdout)
print(suite.stderr)
suite.check_returncode()
if not tests or not all(path in suite.stdout.splitlines() for path in tests):
    raise RuntimeError("Missing upstream test files")
if not re.search(
    r"^18 runs, 95 assertions, 0 failures, 0 errors, 0 skips$",
    suite.stdout,
    re.MULTILINE,
):
    raise RuntimeError("Unexpected Minitest result")

lines = [suite.stdout.rstrip(), "", "HTTP checks (RAILS_ENV=production)"]


def request(addr, method, path, status, body=None):
    client = http.client.HTTPConnection(addr, timeout=30)
    try:
        client.request(
            method,
            path,
            body=json.dumps(body) if body else None,
            headers={"Content-Type": "application/json"},
        )
        response = client.getresponse()
        raw = response.read()
        line = f"{method} {path} -> {response.status}"
        print(line, flush=True)
        lines.append(line)
        if response.status != status:
            raise RuntimeError(f"{line}: {raw[:300]!r}")
        if status == 302:
            return response.getheader("Location")
        if path != "/up":
            return json.loads(raw)
    finally:
        client.close()


with tempfile.TemporaryDirectory() as store:
    for attempt in range(2):
        with subprocess.Popen(
            ["bin/shortener", "-addr", "127.0.0.1:0", "-data-dir", store],
            stdout=subprocess.PIPE,
            text=True,
        ) as server:
            try:
                addr = server.stdout.readline().strip()
                if not addr:
                    raise RuntimeError("Rails server failed to start")
                if attempt == 0:
                    request(addr, "GET", "/up", 200)
                    target = "https://example.org/landing"
                    link = request(
                        addr,
                        "POST",
                        "/api/v1/links",
                        201,
                        {"url": target, "slug": "demo"},
                    )
                    if link["slug"] != "demo" or link["original_url"] != target:
                        raise RuntimeError(link)
                    if request(addr, "GET", "/demo", 302) != target:
                        raise RuntimeError("Incorrect redirect")
                    request(addr, "POST", "/api/v1/links", 422, {"url": "invalid"})
                    request(addr, "GET", "/missing", 404)
                else:
                    lines.append("After restart with the same SQLite database")
                stats = request(addr, "GET", "/api/v1/links/demo/stats", 200)
                if stats["total_clicks"] != 1:
                    raise RuntimeError(stats)
                lines.append("total_clicks = 1")
            finally:
                server.terminate()
                server.wait(timeout=10)
report.write_text("\n".join(lines) + "\n")
