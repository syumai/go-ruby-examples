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
            if not m.isfile() or not parts or ".." in parts:
                continue
            if repo == "rails/rails":
                if not (
                    parts[0] == "tools"
                    and parts[-1] in ["strict_warnings.rb", "test_common.rb"]
                    or parts[0]
                    in [
                        "activerecord",
                        "activemodel",
                        "activesupport",
                        "actionpack",
                        "actionview",
                        "railties",
                        "activejob",
                    ]
                    and len(parts) > 2
                    and parts[1] == "test"
                    and (
                        parts[0] != "activerecord"
                        or parts[2:4] == ["cases", "arel"]
                        or parts[2:5] == ["cases", "adapters", "sqlite3"]
                        or parts[2:]
                        in [
                            ["support", "schema_dumping_helper.rb"],
                            ["support", "adapter_helper.rb"],
                        ]
                    )
                ):
                    continue
            elif parts[0] not in ["lib", "spec", "test"]:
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
for line in P("cruby.txt").read_text().splitlines():
    source, path, digest = line.split()
    dest = P("app/tests") / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.request.urlopen(
        f"https://raw.githubusercontent.com/ruby/ruby/v4.1.0/{source}"
    ).read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    dest.write_bytes(data)
