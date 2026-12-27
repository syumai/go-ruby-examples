import hashlib
import pathlib
import shutil
import tarfile
import urllib.request

P = pathlib.Path
cache = P(".cache/tests")
for line in P("sources.txt").read_text().splitlines():
    repo, tag, digest = line.split()
    tgz = cache / (repo + ".tgz")
    tgz.parent.mkdir(parents=True, exist_ok=True)
    if not tgz.exists():
        tgz.write_bytes(
            urllib.request.urlopen(
                f"https://codeload.github.com/{repo}/tar.gz/refs/tags/{tag}"
            ).read()
        )
    if hashlib.sha256(tgz.read_bytes()).hexdigest() != digest:
        raise ValueError(repo)
    dest = P("app/tests") / repo.split("/")[-1]
    if dest.exists():
        shutil.rmtree(dest)
    with tarfile.open(tgz) as t:
        for m in t:
            parts = m.name.split("/")[1:]
            if (
                not m.isfile()
                or not parts
                or parts[0] not in ["lib", "spec", "test"]
                or ".." in parts
            ):
                continue
            path = dest.joinpath(*parts)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(t.extractfile(m).read())
for line in P("jruby.txt").read_text().splitlines():
    sha, path, digest = line.split()
    dest = P("app/tests/jruby") / P(path).name
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.request.urlopen(
        f"https://raw.githubusercontent.com/jruby/jruby/{sha}/{path}"
    ).read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    dest.write_bytes(data)
# The older gem tag assumes backtick quoting in NameError. Use the
# unmodified test from the exact CRuby release for 3.4 exception text.
data = urllib.request.urlopen(
    "https://raw.githubusercontent.com/ruby/ruby/v3_4_9/test/test_forwardable.rb"
).read()
if (
    hashlib.sha256(data).hexdigest()
    != "8ff69ee1defd5d4dd2b5ca9c34ab5599decd6096bbe91c366b304598ccf76650"
):
    raise ValueError("CRuby test digest")
P("app/tests/forwardable/test/test_cruby.rb").write_bytes(data)
