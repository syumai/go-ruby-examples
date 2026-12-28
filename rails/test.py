import http.client
import json
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from urllib.parse import urlencode, urlsplit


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


def submit(client, page, status, **values):
    html, response = request(client, "GET", page)
    cookie = response.getheader("Set-Cookie").split(";")[0]
    action = re.search(r'<form [^>]*action="([^"]+)"', html)[1]
    fields = dict(
        re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]+)"', html)
    )
    assert fields["authenticity_token"]
    fields.update({f"bean[{key}]": val for key, val in values.items()})
    body, response = request(
        client,
        "POST",
        action,
        status,
        urlencode(fields),
        {"Content-Type": "application/x-www-form-urlencoded", "Cookie": cookie},
    )
    if status == 303:
        return urlsplit(response.getheader("Location")).path
    return body


def create_bean(client):
    html, response = request(client, "GET", "/")
    assert response.getheader("Content-Type").startswith("text/html")
    assert '<turbo-frame id="shelf"' in html
    assert 'src="/assets/application.js"' in html
    for name in ("application", "turbo", "stimulus"):
        module, res = request(client, "GET", f"/assets/{name}.js")
        assert "javascript" in res.getheader("Content-Type")
        assert "export" in module or "Application.start()" in module
    assert "コーヒー豆の棚" in html and "375" in html
    assert html.count('class="card ') == 3
    values = {
        "name": "ケニア <A>",
        "roast": "dark",
        "grams": 65,
        "notes": "<script>bad()</script>",
    }
    request(
        client,
        "POST",
        "/beans",
        422,
        urlencode({f"bean[{key}]": val for key, val in values.items()}),
        {"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert "豆の名前を入力" in submit(
        client, "/beans/new", 422, name=" ", roast="dark", grams=1
    )
    path = submit(client, "/beans/new", 303, **values)
    html, _ = request(client, "GET", path)
    assert "ケニア &lt;A&gt;" in html and "&lt;script&gt;" in html
    assert "残量は" in submit(client, path + "/edit", 422, grams=-1)
    assert submit(client, path + "/edit", 303, grams=45) == path
    query = urlencode({"q": "ケニア", "roast": "dark"})
    result, _ = request(client, "GET", "/?" + query)
    assert result.count('class="card ') == 1 and "ケニア" in result
    assert "条件に合う豆がありません" in request(client, "GET", "/?q=%25")[0]
    assert submit(client, "/beans/1", 303) == "/"
    return path


def check_bean_restart(client, path):
    html, _ = request(client, "GET", path)
    assert "<b>45</b> g" in html
    assert "イルガチェフェ" not in request(client, "GET", "/")[0]
    assert submit(client, path, 303) == "/"
    assert "ケニア" not in request(client, "GET", "/")[0]
    request(client, "GET", path, 302)


with tempfile.TemporaryDirectory() as store:
    env = {"DATA_DIR": store, "SECRET_KEY_BASE": "ab" * 64}
    with server(**env) as client:
        path = create_bean(client)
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
        check_bean_restart(client, path)
        assert json.loads(
            request(client, "GET", "/visits", headers={"Cookie": cookie})[0]
        ) == {"visits": 2}
        assert "Coffee" in request(client, "GET", "/products/1")[0]
        request(client, "DELETE", "/products/1", 204)
        assert "Product not found" in request(client, "GET", "/products/1", 404)[0]
        assert json.loads(request(client, "GET", "/products")[0]) == []
