"""Prepare an offline RubyGems repository from the verified upstream lock."""

import hashlib
import io
import re
import subprocess
import tarfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

notice = re.compile(
    r"(?:mit-license|license|licence|notice|copyright|copying|legal|bsdl|ofl)(?:[.-](?:md|txt|rdoc|rst|html|ja|mit|bsd|apache|2.0))?",
    re.I,
)


def fetch(item):
    key, digest = item
    path = Path(".cache") / (key + ".gem")
    if not path.exists():
        with urllib.request.urlopen(
            "https://rubygems.org/downloads/" + path.name, timeout=60
        ) as response:
            data = response.read()
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(key)
    if not path.exists():
        path.write_bytes(data)
    return path


def stage(guest):
    lock = (guest / "url/Gemfile.lock").read_text()
    entries = re.findall(
        r"^  ([\w.-]+) \(([\w.-]+)\) sha256=([a-f0-9]{64})$", lock, re.MULTILINE
    )
    gems = {
        f"{name}-{ver}": sha
        for name, ver, sha in entries
        if "-" not in ver or ver.endswith("-arm64-darwin")
    }
    if lock.split("BUNDLED WITH")[-1].strip() != "4.0.9":
        raise ValueError("Unexpected Bundler")
    gems["bundler-4.0.9"] = (
        "1f76de64e7c5b5260d5e144f3f709a4369286f9154af08b3199702639860bb3b"
    )
    with ThreadPoolExecutor(6) as pool:
        paths = list(pool.map(fetch, gems.items()))
    repo = guest / "locked"
    (repo / "specifications").mkdir(parents=True)
    subprocess.run(
        [
            "ruby",
            str(Path(__file__).with_name("specs.rb")),
            str(repo),
            *map(str, paths),
        ],
        check=True,
    )
    for path in paths:
        with (
            tarfile.open(path) as gem,
            tarfile.open(
                fileobj=io.BytesIO(gem.extractfile("data.tar.gz").read())
            ) as files,
        ):
            for m in files:
                if (
                    not m.isfile()
                    or not (
                        m.name.startswith(("lib/", "data/", "stdlib/", "core/"))
                        or notice.fullmatch(m.name)
                    )
                    or ".." in Path(m.name).parts
                    or m.name.endswith((".so", ".bundle", ".dll"))
                ):
                    continue
                dest = repo / "gems" / path.stem / m.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(files.extractfile(m).read())
    print(f"Verified {len(paths)} gem archives")
