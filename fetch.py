import concurrent.futures
import hashlib
import io
import pathlib
import tarfile
import urllib.request

P = pathlib.Path


def install(line):
    name, version, *digest = line.split()
    key = f"{name}-{version}"
    file = P(".cache", key + ".gem")
    file.parent.mkdir(exist_ok=True)
    if not file.exists():
        data = urllib.request.urlopen(
            "https://rubygems.org/downloads/" + file.name, timeout=40
        ).read()
        file.write_bytes(data)
    data = file.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if digest != [sha]:
        raise ValueError(key)
    with (
        tarfile.open(fileobj=io.BytesIO(data)) as gem,
        tarfile.open(fileobj=gem.extractfile("data.tar.gz")) as tar,
    ):
        for m in tar:
            if (
                not m.isfile()
                or not m.name.startswith(("lib/", "data/"))
                or ".." in m.name.split("/")
            ):
                continue
            dest = P("app/vendor", key, m.name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(tar.extractfile(m).read())
    return key


with concurrent.futures.ThreadPoolExecutor(6) as pool:
    print(
        "Verified",
        len(list(pool.map(install, P("gems.txt").read_text().splitlines()))),
        "gems",
    )
