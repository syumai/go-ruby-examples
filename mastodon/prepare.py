"""Stage the pinned upstream application, without copying host secrets or node_modules."""
from hashlib import sha256
from pathlib import Path
import os
import io
import shutil
import subprocess
import tarfile
import re

import notices
import schema

WORK = Path(".local")
ROOT = WORK / "guest"
APP = ROOT / "mastodon"
SOURCE = WORK / "mastodon-5.0.4"
WEBPUSH = "9631ac63045cfabddacc69fc06e919b4c13eb913"
GRUBY = os.environ.get("GRUBY", "gruby")


def sources(name, ref, digest):
    archive = WORK / (name + ".tar.gz")
    if not archive.exists():
        url = f"https://codeload.github.com/mastodon/{name}/tar.gz/{ref}"
        subprocess.run(["curl", "--retry", "3", "-fsSL", url, "-o", archive], check=True)
    if sha256(archive.read_bytes()).hexdigest() != digest:
        archive.unlink()
        raise SystemExit(f"Checksum mismatch for {name}")
    with tarfile.open(archive) as tar:
        tar.extractall(WORK, filter="data")


def patch(path, line):
    text = path.read_text()
    if text.count(line) != 1:
        raise ValueError(f"Unexpected source in {path}")
    path.write_text(text.replace(line, ""))


def prepare():
    WORK.mkdir(exist_ok=True)
    for previous in (SOURCE, WORK / f"webpush-{WEBPUSH}"):
        if previous.exists():
            shutil.rmtree(previous)
    sources("mastodon", "refs/tags/v5.0.4",
            "5736414e8fc23e17cc7201b517f8af5318195b664575824c89783e8ee9048661")
    sources("webpush", WEBPUSH,
            "0c42db6388127d528687173400fa81d0b5a63b16a71c287bbbd0beef3c61e4d8")
    lock = (SOURCE / "Gemfile.lock").read_text()
    locked = dict(re.findall(r"^    (\S+) \(([^)]+)\)$", lock, re.M))
    locked["bundler"] = lock.split("BUNDLED WITH")[-1].strip()
    pins = Path("gems.txt").read_text().splitlines()
    if len(pins) != 248 or "revision: " + WEBPUSH not in lock:
        raise ValueError("Unexpected Mastodon dependencies")
    for line in pins:
        name, version, _ = line.split()
        if locked[name] != version:
            raise ValueError(f"Lock mismatch for {name}")
    for command in ("install --immutable", "build:production"):
        subprocess.run(["corepack", "yarn", *command.split()], cwd=SOURCE, check=True)
    if ROOT.exists():
        shutil.rmtree(ROOT)
    APP.mkdir(parents=True)
    for name in ("app", "lib", "db", "config", "public"):
        shutil.copytree(SOURCE / name, APP / name,
                        ignore_dangling_symlinks=True,
                        ignore=shutil.ignore_patterns("*.gz", "*.map") if name == "public" else None)
    shutil.copy2(SOURCE / "public/packs/sw.js", APP / "public/sw.js")
    for name in ("LICENSE", "Gemfile", "Gemfile.lock", "config.ru", ".ruby-version", "package.json", "yarn.lock"):
        shutil.copy2(SOURCE / name, APP / name)
    for name in ("log", "tmp"):
        (APP / name).mkdir()
    for name in ("LICENSE", "boot.rb", "activity.rb", "rails-html-sanitizer.rb", "config.ru"):
        shutil.copy2(name, ROOT / name)
    subprocess.run([GRUBY, "gem", "install", "-cache", WORK, "-dir", ROOT / "vendor", "gems.txt"], check=True)
    # Restore the Rails engine controllers and dashboard views outside lib/.
    for key, folder in (("sidekiq-8.1.8", "web"), ("devise-5.0.4", "app")):
        with tarfile.open(WORK / (key + ".gem")) as gem:
            data = gem.extractfile("data.tar.gz").read()
        with tarfile.open(fileobj=io.BytesIO(data)) as files:
            files.extractall(ROOT / "vendor" / key,
                             members=[f for f in files if f.name.startswith(folder + "/")], filter="data")
    for name in ("lib", "LICENSE"):
        src = WORK / f"webpush-{WEBPUSH}" / name
        dst = ROOT / "vendor/webpush-1.1.0" / name
        (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst)
    (ROOT / "vendor/rdf-3.3.4/VERSION").write_text("3.3.4\n")
    shutil.copytree("rails_gems", ROOT / "rails_gems")
    rails = ROOT / "rails_gems/gems/rails-8.1.4.1"
    rails.mkdir(parents=True)
    shutil.copy2(ROOT / "vendor/rails-8.1.4.1/MIT-LICENSE", rails / "LICENSE")
    shutil.copy2("Gemfile.gruby", ROOT)
    shutil.copy2("database.yml", APP / "config/database.yml")
    schema.build(APP)
    with (APP / "config/environments/production.rb").open("a") as env:
        env.write("\n" + Path("production.rb").read_text())
    subprocess.run([os.environ.get("RUBY", "ruby"), "compile.rb"], check=True)
    patch(APP / "config/boot.rb", "require 'bootsnap/setup' # Speed up boot time by caching expensive operations.\n")
    patch(APP / "config/application.rb", "require_relative '../lib/terrapin/multi_pipe_extensions'\n")
    notices.collect(WORK, ROOT, SOURCE)
    (APP / "config/profile").mkdir()
    initializers = """
        1_hosts active_model_serializers devise doorkeeper inflections mime_types
        session_store vite simple_form propshaft fast_blank content_security_policy
        chewy paperclip single_user_mode i18n active_record_encryption
    """
    for name in initializers.split():
        shutil.copy2(APP / f"config/initializers/{name}.rb", APP / "config/profile")

    hosts = APP / "config/profile/1_hosts.rb"
    hosts.write_text(hosts.read_text().replace("Rails.env.production? || ", ""))
    terms = APP / "app/models/terms_of_service.rb"
    terms.write_text(terms.read_text().replace("now()", "CURRENT_TIMESTAMP"))
    # Numeric tree paths in PostgreSQL become fixed-width, delimited IDs.
    tree = APP / "app/models/concerns/status/threading_concern.rb"
    sql = tree.read_text().replace("ARRAY[id]", "printf('/%020d/', id)")
    sql = sql.replace("path || statuses.id", "path || printf('%020d/', statuses.id)")
    sql = sql.replace("NOT statuses.id = ANY(path)", "instr(path, printf('/%020d/', statuses.id)) = 0")
    sql = sql.replace("array_length(path, 1)", "((length(path) - 1) / 21)")
    tree.write_text(sql)
    # Render the upstream Vite logo without an inline SVG XML transformer.
    branding = APP / "app/helpers/branding_helper.rb"
    branding.write_text(branding.read_text().replace(
        "inline_svg_tag 'logo-symbol-wordmark.svg', class: 'logo logo--wordmark', title: 'Mastodon'",
        "image_tag frontend_asset_path('images/logo-symbol-wordmark.svg'), class: 'logo logo--wordmark', alt: 'Mastodon'"))
    # No PgHero dashboard in the offline profile. Keep the public CSP.
    csp = APP / "config/profile/content_security_policy.rb"
    csp.write_text(csp.read_text().split("Rails.application.reloader.to_prepare do")[0])


if __name__ == "__main__":
    prepare()
