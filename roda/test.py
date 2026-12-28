import http.client
import json
import os
import subprocess
from contextlib import contextmanager


@contextmanager
def server(**env):
    with subprocess.Popen(
        ["./server"],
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


with server() as client:
    for who in ("Ruby", "Go"):
        data, _ = request(client, "GET", "/?name=" + who)
        assert json.loads(data) == {"framework": "roda", "message": f"Hello, {who}!"}
    assert "hello" in request(client, "POST", "/echo", 200, "hello")[0]
