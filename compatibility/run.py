"""Cross-build extension sets from upstream lockfiles and exercise them under WASI."""

import argparse
import hashlib
import io
import subprocess
import tarfile
import urllib.request
from pathlib import Path

root = Path("compatibility")
cache = Path(".cache/compat")
cache.mkdir(exist_ok=True, parents=True)
cli = ["../go-ruby/bin/gruby", "ext", "build", "-pins", "compatibility/extensions.lock"]


def fetch(url, file, digest):
    if not file.exists():
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(url)
        file.write_bytes(data)
    if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(file)
    return file


def prepare_logger():
    file = fetch(
        "https://rubygems.org/downloads/logger-1.7.0.gem",
        Path(".cache/logger-1.7.0.gem"),
        "196edec7cc44b66cfb40f9755ce11b392f21f7967696af15d274dde7edff0203",
    )
    with tarfile.open(file) as archive:
        data = archive.extractfile("data.tar.gz").read()
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(
            cache / "logger",
            members=[m for m in archive if m.name.startswith("lib/")],
            filter="data",
        )


def run(project, rev, digest, expected, args):
    name = project.split("/")[1]
    lock = fetch(
        f"https://raw.githubusercontent.com/{project}/{rev}/Gemfile.lock",
        cache / f"{name}.pinned",
        digest,
    )
    plan = cache / name
    cmd = [*cli, "-lock", str(lock)]
    subprocess.run([*cmd, "-plan", "-output", str(plan)], check=True)
    manifest = (plan / "extensions.lock").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != expected:
        raise ValueError(f"Unexpected native extension set for {project}")
    sdk = Path(".cache") / f"{name}-sdk"
    current = sdk / "current"
    if not args.plan:
        if not args.reuse or not current.is_dir():
            subprocess.run([*cmd, "-wasm-only", "-output", str(sdk)], check=True)
        if (current / "lock.sha256").read_text().strip() != digest or (
            current / "extensions.lock"
        ).read_bytes() != manifest:
            raise ValueError(f"Stale build for {project}. Rebuild without --reuse.")
        subprocess.run(
            ["node", "--no-warnings", "compatibility/check.mjs", current], check=True
        )
    if hashlib.sha256(lock.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Lockfile changed for {project}")
    rows = [line.split() for line in manifest.decode().splitlines()]
    versions = {name: ver for name, ver, *_ in rows}
    return " ".join(
        [
            project,
            str(len(versions)),
            str(len(rows)),
            *(f"{k}={v}" for k, v in sorted(versions.items())),
        ]
    )


parser = argparse.ArgumentParser()
parser.add_argument("--plan", action="store_true", help="only verify source selection")
parser.add_argument(
    "--reuse",
    action="store_true",
    help="reuse existing reactors after lock and manifest checks",
)
parser.add_argument("projects", nargs="*")
args = parser.parse_args()
projects = [line.split() for line in (root / "projects.txt").read_text().splitlines()]
unknown = set(args.projects) - {p[0] for p in projects}
if unknown:
    parser.error(f"Unknown project(s): {sorted(unknown)}")
if not args.plan:
    prepare_logger()
results = []
for project, rev, digest, expected in projects:
    if not args.projects or project in args.projects:
        results.append(run(project, rev, digest, expected, args))
print("\n".join(results))
if not args.plan and not args.projects:
    Path("results/native-compatibility.txt").write_text(
        "WASI extension load and smoke tests (project, gem count, feature count, versions)\n"
        + "\n".join(results)
        + "\n"
    )
