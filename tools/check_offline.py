"""Build isolated examples and smoke-test just the executable with no PATH."""

import os
import shutil
import subprocess
import sys
import tempfile
from http.client import HTTPConnection
from pathlib import Path

examples = [
    "rack",
    "rack/native",
    "roda",
    "sinatra",
    "sinatra/databases",
    "rails",
    "libraries",
    "rails-url-shortener",
]


def check_binary(name, build, dest, mode=None):
    dest.mkdir()
    program = "examples" if name == "libraries" else "server"
    shutil.copy2(build / program, dest / program)
    clean = {"cwd": dest, "env": {"PATH": "", "ADDR": "127.0.0.1:0"}, "text": True}
    notices = subprocess.run(
        [f"./{program}", "licenses", "-strict"], **clean, timeout=60,
        check=True, stdout=subprocess.PIPE,
    ).stdout
    if "github.com/syumai/go-ruby (original code, MIT)" not in notices:
        raise RuntimeError(f"{name}: missing go-ruby notice, update gruby")
    if mode and f"GRUBYNATIVE={mode}" not in notices:
        raise RuntimeError(f"{name}: missing {mode} notices")
    print(name, "standalone licenses verified", flush=True)
    if program == "examples":
        subprocess.run(["./examples"], check=True, **clean)
        return
    with subprocess.Popen(["./server"], stdout=subprocess.PIPE, **clean) as server:
        try:
            addr = server.stdout.readline().strip()
            if not addr:
                raise RuntimeError("no listening address")
            client = HTTPConnection(addr, timeout=45)
            if name == "sinatra/databases":
                client.request("GET", "/notes/43")
                expected = 404
            else:
                client.request(
                    "GET",
                    {"rails": "/", "rails-url-shortener": "/up"}.get(
                        name, "/?name=Ruby"
                    ),
                )
                expected = 200
            response = client.getresponse()
            data = response.read()
            if (
                response.status != expected
                or (mode and f"wasm64-wasi / {mode}".encode() not in data)
                or (name == "rails" and "コーヒー豆の棚".encode() not in data)
                or (name in ("rack", "rack/native", "roda", "sinatra") and b"Hello, Ruby!" not in data)
            ):
                raise RuntimeError((response.status, data[:200]))
            print(name, "standalone HTTP", response.status, flush=True)
            client.close()
        finally:
            server.terminate()
            server.wait(timeout=10)


for name in sys.argv[1:] or examples:
    if name not in examples:
        raise ValueError(name)
    with tempfile.TemporaryDirectory() as tmp:
        build = Path(tmp, "example")
        shutil.copytree(
            name,
            build,
            ignore=shutil.ignore_patterns(
                ".local", ".runtime", "server", "examples", "databases", "__pycache__"
            ),
        )
        env = dict(os.environ, GOPROXY="off", GOWORK="off", GRUBY_OFFLINE="1")
        if name == "rails-url-shortener":
            # Build inputs stay outside the isolated copy, like an installed CLI.
            for sdk in [Path(name, ".runtime"), Path(".cache/locked-sdk")]:
                cli = sdk / "current/go-ruby/bin/gruby"
                if cli.is_file():
                    env.setdefault("GRUBY", str(cli.resolve()))
                    break
        print("Testing", name, flush=True)
        modes = ("link", "load") if name == "rack/native" else (None,)
        for mode in modes:
            if mode:
                env["GRUBYNATIVE"] = mode
            subprocess.run(["make", "build"], cwd=build, env=env, check=True)
            check_binary(name, build, Path(tmp, mode or "standalone"), mode)
            subprocess.run(["make", "test"], cwd=build, env=env, check=True)
