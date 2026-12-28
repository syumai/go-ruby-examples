import http.client
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from urllib.parse import urlencode


@contextmanager
def server(**env):
    with subprocess.Popen(
        ["./server"]
        + (
            ["-env", "GRUBY_LOCAL=0", "-db", "pg=GRUBY_PG", "-db", "mysql2=GRUBY_MYSQL"]
            if remote
            else []
        ),
        env=dict(os.environ, ADDR="127.0.0.1:0", **env),
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        try:
            addr = proc.stdout.readline().strip()
            if not addr:
                raise RuntimeError("server failed to start")
            yield http.client.HTTPConnection(addr, timeout=30)
        finally:
            proc.terminate()
            proc.wait(timeout=10)


def request(client, method, path, status=200, body=None, headers=None):
    client.request(method, path, body, headers or {})
    response = client.getresponse()
    data = response.read().decode()
    print(method, path, response.status)
    if response.status != status:
        raise RuntimeError(data)
    return data, response


remote = "--integration" in sys.argv
with server() as client:
    text = "Ruby's 日本語 café & <tea>"
    body = urlencode(
        {
            "html": """<main><p class="note">Ruby's 日本語 café &amp; &lt;tea&gt;</p></main>""",
            "xml": '<notes><note id="42"/></notes>',
            "secret": "test-only",
        }
    )
    request(
        client,
        "POST",
        "/notes",
        201,
        body,
        {"Content-Type": "application/x-www-form-urlencoded"},
    )
    data, _ = request(client, "GET", "/notes/42")
    assert json.loads(data) == (
        {"postgres": text, "mysql": text} if remote else {"sqlite": text}
    )
    request(client, "GET", "/notes/43", 404)
