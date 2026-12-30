"""Collect upstream notices alongside the application. Never infer permission from a scanner result."""
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import subprocess
import tarfile


def collect(work, root, source):
    vendor = root / "vendor"
    texts = {}
    for line in Path("notices.txt").read_text().splitlines():
        key, digest, url = line.split()
        data = subprocess.check_output(["curl", "--retry", "3", "-fsSL", url])
        if sha256(data).hexdigest() != digest:
            raise ValueError("Notice changed: " + url)
        texts[key] = data
        if (vendor / key).is_dir():
            (vendor / key / "LICENSE").write_bytes(data)
    (vendor / "forwardable-1.4.0/BSDL").write_bytes(texts["bsd"])

    files = {
        "bundler-4.1.1": "MIT.txt",
        "cbor-0.6.2.2": "README.rdoc",
        "httpclient-2.11.0": "README.md",
        "jd-paperclip-azure-3.0.0": "README.md",
        "json-ld-3.3.2": "UNLICENSE",
        "json-ld-preloaded-3.3.2": "UNLICENSE",
        "minitest-6.1.0": "README.rdoc",
        "rdf-3.3.4": "UNLICENSE",
        "wisper-2.0.1": "README.md",
    }
    # These gems refer to MIT in their READMEs. Include that reference,
    # their gemspec authors and the permission text without changing attribution.
    authors = {
        "android_key_attestation-0.3.0": "Bart de Water",
        "safety_net_attestation-0.5.0": "Bart de Water",
        "bloom_fit-1.2.0": "Ryan McGeary, Beshad Talayeminaei, Ilya Grigorik",
        "http_accept_language-2.1.1": "iain",
    }
    for key, filename in (files | dict.fromkeys(authors, "README.md")).items():
        with tarfile.open(work / (key + ".gem")) as gem:
            data = gem.extractfile("data.tar.gz").read()
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            notice = archive.extractfile(filename).read()
        if key in authors:
            notice += f"\nGem authors: {authors[key]}\nMIT License\n".encode()
            notice += Path("LICENSE").read_bytes().split(b"\n\n", 2)[2]
        if key.startswith("cbor-"):
            notice += b"\n" + texts["apache"]
        if key.startswith("httpclient-"):
            notice += b"\n" + texts["forwardable-1.4.0"]
        (vendor / key / "LICENSE").write_bytes(notice)
    omniauth = root / "rails_gems/gems/omniauth-2.4.2"
    omniauth.mkdir()
    shutil.copy2(vendor / "omniauth-2.4.2/LICENSE.md", omniauth / "LICENSE")

    # Include the build dependency tree as a conservative superset of Vite inputs.
    with (root / "NOTICE.frontend.txt").open("w") as out:
        modules = source / "node_modules"
        for manifest in sorted(modules.rglob("package.json")):
            if manifest.parent.parent.name != "node_modules" and not manifest.parent.parent.name.startswith("@"):
                continue
            pkg = json.loads(manifest.read_text())
            print(pkg.get("name"), pkg.get("version"), pkg.get("license", "Review upstream"), file=out)
            for file in sorted(manifest.parent.iterdir()):
                if file.is_file() and file.name.upper().startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE")):
                    print(file.read_text(errors="replace"), file=out)
