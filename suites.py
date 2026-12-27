"""Execute unchanged test files in independent gruby processes."""

import os
import re
import subprocess
from pathlib import Path

logs = Path("results")
logs.mkdir(exist_ok=True)
rows = [
    "| Suite | Tests | Assertions | Failures | Errors | Skips / omissions |",
    "|---|---:|---:|---:|---:|---:|",
]
failed = []
rails = [
    "activesupport",
    "activemodel",
    "actionpack",
    "activerecord",
    "activerecord_sqlite",
    "actionview",
    "railties",
    "activejob",
]
for name in [
    *rails,
    "sqlite3",
    "rack",
    "roda",
    "sinatra",
    "csv",
    "uri",
    "strscan",
    "set",
    "base64",
    "tsort",
    "shellwords",
    "forwardable",
    "jruby",
]:
    p = subprocess.run(
        [
            os.getenv("GRUBY", "../go-ruby/bin/gruby"),
            "-root",
            "app",
            "-e",
            'load "/rails_suites.rb"' if name in rails else 'load "/suites.rb"',
            name,
        ],
        check=False,
        capture_output=True,
        timeout=120,
    )
    text = (p.stdout + p.stderr).decode("utf8", "replace")
    (logs / (name + ".txt")).write_text(text)
    m = re.search(
        r"(\d+) (?:tests|runs), (\d+) assertions, (\d+) failures, (\d+) errors, (?:\d+ pendings, )?(\d+) (?:skips|omissions)",
        text,
    )
    ok = p.returncode == 0 and m and int(m[1]) > 0 and m[3] == m[4] == "0"
    if not ok:
        failed.append(name)
    rows.append(
        "| ["
        + name
        + "]("
        + name
        + ".txt) | "
        + (" | ".join(m.groups()) if m else "startup error | - | - | - | -")
        + " |"
    )
    print(rows[-1], flush=True)
(logs / "README.md").write_text(
    "# Selected upstream tests on gruby\n\n" + "\n".join(rows) + "\n"
)
if failed:
    raise SystemExit("Failed: " + ", ".join(failed))
