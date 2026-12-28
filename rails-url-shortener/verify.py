"""Run the complete upstream Minitest suite, then exercise a live loopback server."""

import hashlib
import http.client
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

report = Path("results/rails-url-shortener.txt")
guest = Path(".cache/oss-guest")
expected = {
    "Gemfile": "a18749310df25551f4b4a06f447ef85d27086031a528a6da9a1af7e549f67191",
    "Gemfile.lock": "77debd979ad2adb584b9758893a05ec29a5ce6ae09e5e1747ba0bfca2bd6d940",
}


def verify_upstream():
    for name, digest in expected.items():
        if hashlib.sha256((guest / "url" / name).read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"Upstream {name} changed")


verify_upstream()
tests = sorted(
    "/" + p.relative_to(guest).as_posix()
    for p in (guest / "url/test").rglob("*_test.rb")
)
gruby = os.environ.get("GRUBY", ".cache/locked-sdk/current/go-ruby/bin/gruby")
native = subprocess.run(
    [gruby, "-root", str(guest), "-e", 'load "/host/native.rb"'],
    stdout=subprocess.PIPE,
    text=True,
    timeout=120,
    check=True,
)
print(native.stdout)
if "Loaded 14 static features from 13 locked gems" not in native.stdout:
    raise RuntimeError("Incomplete native build")
suite = subprocess.run(
    [gruby, "-root", str(guest), "-e", 'load "/host/test.rb"'],
    capture_output=True,
    text=True,
    timeout=180,
    check=False,
)
print(suite.stdout)
print(suite.stderr)
suite.check_returncode()
count = 70 if os.environ.get("OFFLINE_EXAMPLE") else 88
if f"Bundler 4.0.9, frozen, /url/Gemfile.lock, {count} specs" not in suite.stdout:
    raise RuntimeError("Expected the frozen upstream bundle")
if not tests or not all(path in suite.stdout.splitlines() for path in tests):
    raise RuntimeError("Missing upstream test files")
if not re.search(
    r"^18 runs, 95 assertions, 0 failures, 0 errors, 0 skips$",
    suite.stdout,
    re.MULTILINE,
):
    raise RuntimeError("Unexpected Minitest result")

lines = [
    native.stdout.rstrip(),
    suite.stdout.rstrip(),
    "",
    "HTTP checks (RAILS_ENV=production)",
]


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
            [
                str(
                    Path(__file__)
                    .resolve()
                    .with_name(
                        "server" if os.environ.get("OFFLINE_EXAMPLE") else "dev-run"
                    )
                )
            ],
            env=dict(
                os.environ,
                GRUBY=gruby,
                GUEST_ROOT=str(guest),
                ADDR="127.0.0.1:0",
                DATA_DIR=store,
            ),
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
verify_upstream()
lines.extend(["", "Verified upstream SHA-256 before and after execution"])
lines.extend(f"{name} {digest}" for name, digest in expected.items())
report.write_text("\n".join(lines) + "\n")
