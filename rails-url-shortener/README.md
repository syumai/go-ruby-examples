# Running a third-party Rails application

[Rodzman's Rails URL Shortener](https://github.com/Rodzman/rails-url-shortener/tree/aa178636bf98bbcd1f817c572bfd738d0283e20f)
is an MIT-licensed API for creating short links, recording redirects and
aggregating traffic. The [preparation script](prepare.py) checks the SHA-256
of the source archive before extracting it into .cache/oss-guest/url.
The upstream source, tests, test helper and license remain unchanged.

Preparation needs a host Ruby with RubyGems to read package metadata and
a system zoneinfo directory at /usr/share/zoneinfo. From the examples
repository root with a sibling go-ruby checkout, run

```sh
make shortener-test
```

The first phase runs all four upstream test files with gruby. These include
validation, expiration, redirect tracking, statistics and the creation rate
limit. The second phase boots the upstream config.ru with RAILS_ENV=production
on a loopback port. It checks HTTP responses without following the external
redirect, restarts with the same temporary SQLite directory, and checks that
the click count survived. See the [recorded run](../results/rails-url-shortener.txt).

## Try the API

```sh
make shortener
mkdir -p .cache/link-data
bin/shortener -data-dir .cache/link-data
```

In a second terminal run

```sh
url=http://127.0.0.1:9292
curl -i "$url/up"
curl -i -H 'Content-Type: application/json' -d '{"url":"https://example.org/landing","slug":"demo"}' "$url/api/v1/links"
curl -i "$url/demo"
curl "$url/api/v1/links/demo/stats"
```

The server listens over plain HTTP on loopback. Upstream production settings
assume a TLS proxy, so generated short URLs use HTTPS. Use the local HTTP URL
above when testing. Use a dedicated directory and one writer. Omit -data-dir
to start with a new guest database each time. Set a stable SECRET_KEY_BASE to
preserve the visitor hashing salt across restarts.

## Frozen upstream bundle

Both test and production boot use the original Gemfile and Gemfile.lock.
[Preparation](locked.py) reads CHECKSUMS and verifies all 87 selected
dependency archives, plus the separately pinned Bundler 4.0.9 archive.
The guest uses an isolated RubyGems repository. Its [boot code](host/boot.rb)
sets BUNDLE_FROZEN, checks every selected dependency against the parsed
lockfile and checks the active Ruby versions of Rails 8.1.3.1, Rack 3.2.7,
sqlite3 2.9.6 and JSON 2.21.2. It runs the upstream migrations on boot.
The test runner compares the original SHA-256 digests of both files before
and after execution. The Rails 8.1.4.1 sample and its gem list are separate.

## WASI compatibility limits

The lock lists Darwin and Linux targets. It has no wasm32-wasi target.
Bundler selects the locked arm64-darwin variant for package resolution.
The host extracts only Ruby sources and data, strips extension build
instructions from the staged gemspecs and excludes native shared libraries.
The guest remains CRuby 4.1.0 on WASI, while upstream specifies Ruby 3.3.6.
The precompiled sqlite3 and Nokogiri packages target older Ruby ABIs.

The Ruby package versions are locked. Native implementations still come
from go-ruby, including the sqlite3 2.12.0 extension and CRuby's JSON
parser. The adapter translates JSON parser options and uses the existing
HTML compatibility layer. This does not establish binary compatibility
with the locked Darwin extensions. The minimal URL shortener requires
neither XML parsing nor a full Nokogiri DOM.

Go serves HTTP. The host skips Puma and debugger auto-loading, disables
Bootsnap caching and connection reaping, and uses lazy loading in production
to avoid unused WebSocket dependencies. Tests run serially.
