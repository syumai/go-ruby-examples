import http.client
import json
import os
import subprocess
import tempfile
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


with tempfile.TemporaryDirectory() as store:
    env = {"DATA_DIR": store, "SECRET_KEY_BASE": "ab" * 64}
    with server(**env) as client:
        for who in ("Ruby", "Go"):
            data, _ = request(client, "GET", "/?name=" + who)
            assert json.loads(data) == {
                "framework": "rails",
                "message": f"Hello, {who}!",
            }

        assert "<h1>Hello, World!</h1>" in request(client, "GET", "/hello/World")[0]
        data, response = request(client, "GET", "/visits")
        assert json.loads(data) == {"visits": 1}
        cookie = response.getheader("Set-Cookie").split(";")[0]
        headers = {"Content-Type": "application/json"}

        def product(name):
            return json.dumps({"product": {"name": name}})

        request(client, "POST", "/products", 201, product("Tea"), headers)
        assert "Tea" in request(client, "GET", "/products/1")[0]
        assert (
            "blank"
            in request(client, "POST", "/products", 422, product(""), headers)[0]
        )
        request(client, "PATCH", "/products/1", 200, product("Coffee"), headers)
        assert (
            "blank"
            in request(client, "PATCH", "/products/1", 422, product(""), headers)[0]
        )
        assert "Coffee" in request(client, "GET", "/products")[0]
    with server(**env) as client:
        assert json.loads(
            request(client, "GET", "/visits", headers={"Cookie": cookie})[0]
        ) == {"visits": 2}
        assert "Coffee" in request(client, "GET", "/products/1")[0]
        request(client, "DELETE", "/products/1", 204)
        assert "Product not found" in request(client, "GET", "/products/1", 404)[0]
        assert json.loads(request(client, "GET", "/products")[0]) == []
