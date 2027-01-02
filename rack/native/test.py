import json
import os
import subprocess
from http.client import HTTPConnection
from urllib.parse import quote

with subprocess.Popen(
    ["./server", "-snapshot", os.getenv("GRUBY_SNAPSHOT", "0"), "-workers", "2"], env={"PATH": "", "ADDR": "127.0.0.1:0"},
    stdout=subprocess.PIPE, text=True,
) as server:
    try:
        addr = server.stdout.readline().strip()
        if not addr:
            raise RuntimeError("server failed to start")
        client = HTTPConnection(addr, timeout=30)

        def get(path):
            client.request("GET", path)
            response = client.getresponse()
            body = response.read().decode()
            assert response.status == 200, body
            return body

        status = json.loads(get("/status"))
        print(status)
        assert status["platform"] == "wasm64-wasi"
        assert status["mode"] in ("link", "load")
        if os.getenv("GRUBYNATIVE"):
            assert status["mode"] == os.environ["GRUBYNATIVE"]
        assert status["gems"] == {
            "bcrypt": "3.1.22", "erb": "6.1.0",
            "fast_blank": "1.0.1", "websocket-driver": "0.9.2",
        }
        assert "Hello, Ruby!" in get("/?name=" + quote("　"))
        assert "Hello, &lt;豆&amp;&gt;!" in get("/?name=" + quote("<豆&>"))
        client.request("GET", "/?name=" + "x" * 1025)
        response = client.getresponse()
        assert response.status == 400, response.read()
        client.close()
    finally:
        server.terminate()
        server.wait(timeout=10)
