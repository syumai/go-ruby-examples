"""Maintainer tool. Run make prepare shortener before refreshing offline sources."""

import gzip
import tarfile
from pathlib import Path

cache = Path(".cache")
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


if __name__ == "__main__":
    gems()
    shortener()
