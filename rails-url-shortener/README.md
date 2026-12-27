# Running a third-party Rails application

[Rodzman's Rails URL Shortener](https://github.com/Rodzman/rails-url-shortener/tree/aa178636bf98bbcd1f817c572bfd738d0283e20f)
is an MIT-licensed API for creating short links, recording redirects and
aggregating traffic. The [preparation script](prepare.py) checks the SHA-256
of the source archive before extracting it into .cache/oss-guest/url.
The upstream source, tests, test helper and license remain unchanged.

From the examples repository root with a sibling go-ruby checkout, run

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

## Runtime differences

The pinned project specifies Ruby 3.3.6 and locks Rails 8.1.3.1 and sqlite3
2.9.6. The guest uses CRuby 4.1.0, Rails 8.1.4.1 and sqlite3 2.12.0.
The guest runs the upstream Active Record migrations on boot.
The host selects a [minimal Gemfile](host/Gemfile) with the staged libraries.
Go serves HTTP in place of Puma. A no-op bootsnap/setup disables native code
caching. Production uses lazy loading to avoid unused Action Cable websocket
dependencies. The host disables background connection reaping, loads CRuby's
error_highlight for Rails error pages, and runs tests serially. This verifies
the API under these settings. It does not test Puma, WebSockets or the full
upstream dependency lockfile.
