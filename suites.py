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
# Minimum run count and maximum upstream omissions for each pinned suite.
# Keep the limits separate from generated logs so a regression cannot
# overwrite its own baseline.
limits = {
    "activesupport": (876, 0),
    "activemodel": (981, 0),
    "activemodel_railtie": (5, 0),
    "actionpack": (547, 0),
    "activerecord": (772, 0),
    "activerecord_sqlite": (27, 0),
    "actionview": (159, 0),
    "railties": (65, 0),
    "activejob": (61, 0),
    "sqlite3": (318, 13),
    "rack": (249, 0),
    "roda": (252, 0),
    "sinatra": (480, 1),
    "csv": (385, 0),
    "uri": (36, 0),
    "strscan": (191, 0),
    "set": (78, 4),
    "base64": (9, 0),
    "tsort": (8, 0),
    "shellwords": (11, 0),
    "forwardable": (27, 0),
    "jruby": (46, 0),
}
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
    minimum, allowed_skips = limits.pop(name)
    if totals[0] < minimum or totals[4] > allowed_skips:
        print(f"{name}: expected >= {minimum} runs and <= {allowed_skips} omissions, got {totals}")
        ok = False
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
if limits:
    raise SystemExit("Suites not run: " + ", ".join(limits))
if failed:
    raise SystemExit("Failed: " + ", ".join(failed))
