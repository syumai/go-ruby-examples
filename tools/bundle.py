"""Maintainer tool. Run make prepare shortener before refreshing offline sources."""

import gzip
import re
import shutil
import subprocess
import tarfile
from pathlib import Path

cache = Path(".cache")
web = ["rack", "roda", "sinatra", "rails", "sinatra/databases"]
standard = web + ["libraries"]
short = "rails-url-shortener"


def pack(output, entries):
    with (
        gzip.GzipFile(str(output), "wb", mtime=0, compresslevel=5) as stream,
        tarfile.open(fileobj=stream, mode="w|") as archive,
    ):
        for src, dest in entries:
            for path in [src, *sorted(src.rglob("*"))]:
                if (
                    path.name in (".DS_Store", "credentials.yml.enc")
                    or path.is_symlink()
                ):
                    continue
                info = archive.gettarinfo(
                    str(path), str(Path(dest) / path.relative_to(src))
                )
                info.mtime = info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mode = 0o755 if info.isdir() else 0o644
                if info.isdir():
                    archive.addfile(info)
                else:
                    with path.open("rb") as f:
                        archive.addfile(info, f)


def runtime(dirs, locked=False):
    base = cache / ("shortvendor" if locked else "solo")
    sdk = cache / "locked-sdk/current/go-ruby" if locked else Path("../go-ruby")
    vendor = base / "vendor"
    subprocess.run(
        [
            "go",
            "mod",
            "vendor",
            *(["-modfile=.cache/shortener.mod"] if locked else []),
            "-o",
            vendor,
        ],
        check=True,
    )
    (base / "go.mod").write_text(
        Path("go.mod").read_text().split("replace ")[0].rstrip() + "\n"
    )
    modules = vendor / "modules.txt"
    modules.write_text(
        re.sub(
            r"^# github.com/syumai/go-ruby => .*\n| => .*",
            "",
            modules.read_text(),
            flags=re.MULTILINE,
        )
    )
    entries = [
        (vendor, "vendor"),
        (base / "go.mod", "go.mod"),
        (Path("licenses/go"), "licenses/go"),
    ]
    entries += [
        (sdk / "cmd/gruby" / name, "cmd/gruby/" + name)
        for name in ["ext.go", "licenses.go", "main.go"]
    ]
    dest = Path(dirs[0], "runtime.tar.gz")
    pack(dest, entries)
    for d in dirs[1:]:
        shutil.copyfile(dest, Path(d, dest.name))


def gems():
    sinatra = "rack rack-protection rack-session sinatra tilt logger base64 mustermann"
    libs = """racc rack rack-test mustermann mustache liquid sequel tilt erubi builder rouge kramdown rexml csv base64 hashie dry-inflector i18n concurrent-ruby minitest diff-lcs rspec-support rspec-expectations ruby-progressbar colorize multi_json jwt addressable public_suffix zeitwerk semantic tomlrb unicode-display_width terminal-table logger activesupport activemodel tzinfo connection_pool benchmark drb"""
    all_gems = {
        n: Path("app/vendor", n + "-" + v)
        for n, v, _ in map(str.split, Path("gems.txt").read_text().splitlines())
    }
    rails = set(all_gems) - {
        "roda",
        "sinatra",
        "rack-protection",
        "mustache",
        "liquid",
        "sequel",
        "tilt",
        "rouge",
        "kramdown",
        "hashie",
        "dry-inflector",
        "diff-lcs",
        "rspec-support",
        "rspec-expectations",
        "ruby-progressbar",
        "colorize",
        "multi_json",
        "jwt",
        "addressable",
        "public_suffix",
        "semantic",
        "tomlrb",
        "unicode-display_width",
        "terminal-table",
        "mustermann",
        "minitest-global_expectations",
        "minitest-hooks",
        "test-unit",
        "power_assert",
    }
    groups = {
        "rack": ["rack"],
        "roda": ["rack", "roda"],
        "sinatra": sinatra.split(),
        "sinatra/databases": sinatra.split(),
        "libraries": libs.split(),
        "rails": rails,
    }
    for d, names in groups.items():
        entries = [(all_gems[name], all_gems[name]) for name in sorted(names)]
        if d == "rails":
            entries.extend(
                (Path("app", name), "app/" + name)
                for name in ("rails_gems", "rails_support")
            )
        if d == "libraries":
            entries.extend(
                [
                    (Path("app/setup.rb"), "app/setup.rb"),
                    (cache / "colorize-1.1.0.gem", "sources/colorize-1.1.0.gem"),
                ]
            )
        pack(Path(d, "guest.tar.gz"), entries)


def shortener():
    guest = cache / "oss-guest"
    dest = Path(".cache/oss-guest")
    entries = [
        (guest / name, dest / name)
        for name in [
            "rails_support",
            "url",
            "usr/share/zoneinfo/UTC",
            "usr/share/zoneinfo/Etc/UTC",
            "usr/share/zoneinfo/zone.tab",
            "usr/share/zoneinfo/iso3166.tab",
        ]
    ]
    for kind in ("gems", "specifications"):
        for path in sorted((guest / "locked" / kind).iterdir()):
            if not path.name.startswith(("brakeman-", "bundler-audit-")):
                entries.append((path, dest / "locked" / kind / path.name))
    pack(Path(short, "guest.tar.gz"), entries)


def runners():
    # Preserve each example's special targets following the common rules.
    common = Path("tools/standalone.mk").read_text()
    web_rules = Path("tools/web.mk").read_text()
    for name in [*standard, short]:
        directory = Path(name)
        makefile = directory / "Makefile"
        text = makefile.read_text()
        start = text.index("# Offline commands")
        end = text.index("fi\n", text.index("\nclean:")) + 3
        text = text[:start] + common + text[end:]
        if name in web:
            start = text.index("stage: .local/ready")
            end = (
                text.index("\n.PHONY: integration")
                if name == "sinatra/databases"
                else len(text)
            )
            text = text[:start] + web_rules + text[end:]
            runner = (
                Path("main.go")
                .read_text()
                .replace("flag.Arg(0)", 'os.Getenv("EXAMPLE")')
            )
            runner = runner.replace("run make prepare first", "missing vendor files")
            if name == "sinatra/databases":
                runner = runner.replace(
                    "env := []string{", 'env := []string{"GRUBY_LOCAL=1", '
                )
            (directory / "runner.go.in").write_text(runner)
        makefile.write_text(text)
        shutil.copyfile("LICENSE", directory / "LICENSE")


if __name__ == "__main__":
    runners()
    runtime(standard)
    runtime([short], locked=True)
    gems()
    shortener()
