"""Exercise only the executable in a directory with no other application files."""
import http.client
import json
import os
import re
import selectors
import shutil
import subprocess
import tempfile
import sys
from contextlib import contextmanager
from urllib.parse import urlsplit


@contextmanager
def isolated_server(browser=False):
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy2("server", tmp)
        with subprocess.Popen(["./server"], cwd=tmp, env={"PATH": "", "ADDR": "127.0.0.1:9292" if browser else "127.0.0.1:0"},
                              stdout=subprocess.PIPE, text=True) as server:
            try:
                with selectors.DefaultSelector() as ready:
                    ready.register(server.stdout, selectors.EVENT_READ)
                    if not ready.select(480):
                        raise TimeoutError("Mastodon startup exceeded 480s")
                addr = server.stdout.readline().strip()
                if not re.fullmatch(r"127\.0\.0\.1:\d+", addr):
                    raise RuntimeError(f"Mastodon failed to start: {addr!r}")
                print("Listening on", addr)
                yield addr
                assert os.listdir(tmp) == ["server"]
            finally:
                server.terminate()
                try:
                    server.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    server.kill()


def verify(addr):
    client = http.client.HTTPConnection(addr, timeout=420)

    def get(path, status=200):
        client.request("GET", path, headers={"Host": "localhost:9292"})
        res = client.getresponse()
        data = res.read()
        print(res.status, path, len(data), flush=True)
        assert res.status == status, (path, data[:240])
        return data

    def api(path):
        return json.loads(get(path))

    assert get("/health") == b"OK"
    page = get("/").decode()
    state = json.loads(re.search(r'<script id="initial-state"[^>]*>(.*?)</script>', page, re.S)[1])
    assert state["meta"]["version"] == "5.0.4"
    assert 'id="mastodon"' in page
    for pattern in (r'src="(/packs/application-[^"]+\.js)"', r'href="(/packs/[^"]+\.css)"'):
        assert len(get(re.search(pattern, page)[1])) > 100
    manifest = api("/manifest")
    assert manifest["name"] == "Mastodon"
    assert get(urlsplit(manifest["icons"][0]["src"]).path).startswith(b"\x89PNG")
    discovery = api("/.well-known/nodeinfo")
    info = api(urlsplit(discovery["links"][0]["href"]).path)
    assert info["software"] == {"name": "mastodon", "version": "5.0.4"}
    assert "activitypub" in info["protocols"]
    assert api("/.well-known/oauth-authorization-server")["token_endpoint"].endswith("/oauth/token")
    assert api("/api/v2/instance")["api_versions"]["mastodon"] == 12
    assert api("/api/v1/instance")["version"] == "5.0.4"
    assert any(item["code"] == "ja" for item in api("/api/v1/instance/languages"))
    get("/api/v1/accounts/verify_credentials", 401)
    post = api("/api/v1/statuses/1")
    assert post["account"]["username"] == "gruby" and "Hello from Mastodon" in post["content"]
    for path in ("/api/v1/timelines/public", "/api/v1/trends/statuses", "/api/v1/accounts/1/statuses"):
        assert post["id"] in [item["id"] for item in api(path)]
    assert api("/api/v1/statuses/1/context")["descendants"][0]["id"] == "2"
    assert api("/api/v1/statuses/2/context")["ancestors"][0]["id"] == "1"
    assert b'initial-state' in get("/@gruby/1")
    assert b'user[email]' in get("/auth/sign_in")
    client.request("POST", "/api/v1/statuses", body=b"")
    response = client.getresponse()
    response.read()
    assert response.status == 405
    client.close()


if __name__ == "__main__":
    browser = "--browser" in sys.argv
    with isolated_server(browser) as address:
        verify(address)
        if browser:
            subprocess.run(["node", "browser.cjs"], check=True)
