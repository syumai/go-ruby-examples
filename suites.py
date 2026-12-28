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
    "activemodel_railtie",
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
    selectors = [[]]
    if name == "activemodel_railtie":
        # Each test initializes a Rails application and needs its own VM.
        path = Path("app/tests/rails/activemodel/test/cases/railtie_test.rb")
        cases = re.findall(r'^  test "([^"]+)" do', path.read_text(), re.M)
        if not cases or len(set(cases)) != len(cases):
            raise ValueError("Missing or duplicate Railtie tests")
        selectors = [["test_" + "_".join(case.split())] for case in cases]
    totals = [0] * 5
    output = []
    ok = True
    for selector in selectors:
        p = subprocess.run(
            [
                os.getenv("GRUBY", "gruby"),
                "-root",
                "app",
                "-e",
                'load "/rails_suites.rb"' if name in rails else 'load "/suites.rb"',
                name,
                *selector,
            ],
            check=False,
            capture_output=True,
            timeout=120,
        )
        text = (p.stdout + p.stderr).decode("utf8", "replace")
        output.append(text)
        m = re.search(
            r"(\d+) (?:tests|runs), (\d+) assertions, (\d+) failures, (\d+) errors, (?:\d+ pendings, )?(\d+) (?:skips|omissions)",
            text,
        )
        if not m:
            ok = False
            continue
        counts = list(map(int, m.groups()))
        totals = [a + b for a, b in zip(totals, counts)]
        if p.returncode or not counts[0] or counts[2] or counts[3]:
            ok = False
        if selector and (counts[0] != 1 or not counts[1] or counts[4]):
            ok = False
    (logs / (name + ".txt")).write_text("\n".join(output))
    if not ok:
        failed.append(name)
    rows.append(
        "| ["
        + name
        + "]("
        + name
        + ".txt) | "
        + (" | ".join(map(str, totals)) if ok else "failed | - | - | - | -")
        + " |"
    )
    print(rows[-1], flush=True)
(logs / "README.md").write_text(
    "# Selected upstream tests on gruby\n\n" + "\n".join(rows) + "\n"
)
if failed:
    raise SystemExit("Failed: " + ", ".join(failed))
