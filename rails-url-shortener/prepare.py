"""Stage the complete pinned upstream application without editing any files."""

import hashlib
import io
import shutil
import tarfile
import urllib.request
from pathlib import Path

from locked import stage

repo = "Rodzman/rails-url-shortener"
revision = "aa178636bf98bbcd1f817c572bfd738d0283e20f"
digest = "20b0050d3dbe5cf709dee70ba369982c2289963dcc06c5bcac250aa2cd9023a4"
guest = Path(".cache/oss-guest")
cache = Path(".cache") / f"shortener-{revision}.tar.gz"
cache.parent.mkdir(exist_ok=True)
if cache.exists():
    data = cache.read_bytes()
else:
    with urllib.request.urlopen(
        f"https://codeload.github.com/{repo}/tar.gz/{revision}", timeout=60
    ) as response:
        data = response.read()
if hashlib.sha256(data).hexdigest() != digest:
    raise ValueError("unexpected upstream archive digest")
cache.write_bytes(data)
if guest.exists():
    shutil.rmtree(guest)
guest.mkdir()
with tarfile.open(fileobj=io.BytesIO(data)) as archive:
    for member in archive:
        parts = Path(member.name).parts
        if parts[0] != f"rails-url-shortener-{revision}" or ".." in parts:
            raise ValueError(member.name)
        dest = guest.joinpath("url", *parts[1:])
        if member.isdir():
            dest.mkdir(parents=True, exist_ok=True)
        elif member.isfile():
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(archive.extractfile(member).read())
        else:
            raise ValueError(member.name)

stage(guest)
shutil.copytree(
    "/usr/share/zoneinfo",
    guest / "usr/share/zoneinfo",
    ignore=shutil.ignore_patterns("localtime", "posix", "right"),
)
shutil.copytree("app/rails_support", guest / "rails_support")
shutil.copytree(Path(__file__).parent / "host", guest / "host")
print(f"Staged {repo}@{revision}")
