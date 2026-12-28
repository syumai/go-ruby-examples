"""Exercise each standalone example outside its checkout, with an empty module cache."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

examples = [
    "rack",
    "roda",
    "sinatra",
    "sinatra/databases",
    "rails",
    "libraries",
    "rails-url-shortener",
]
for name in sys.argv[1:] or examples:
    if name not in examples:
        raise ValueError(name)
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp, "example")
        shutil.copytree(
            name,
            dest,
            ignore=shutil.ignore_patterns(".local", "databases", "__pycache__"),
        )
        env = dict(
            os.environ,
            GOMODCACHE=str(Path(tmp, "modules")),
            GOPROXY="off",
            GOWORK="off",
        )
        print(f"Testing {name}", flush=True)
        subprocess.run(["make", "test"], cwd=dest, env=env, check=True)
