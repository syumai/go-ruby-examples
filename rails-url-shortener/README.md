# Running a third-party Rails application

[Rodzman's Rails URL Shortener](https://github.com/Rodzman/rails-url-shortener/tree/aa178636bf98bbcd1f817c572bfd738d0283e20f)
is an MIT-licensed API for creating short links, recording redirects and
aggregating traffic.

Use GNU Make, tar, gzip and a **lockfile-specific gruby** installed as
`gruby-shortener`. This app needs 14 static features, including sqlite3 2.9.6
and JSON 2.21.2. The standard interpreter has different versions.
Set `GRUBY` to the absolute path of your matching executable if named differently.

To prepare this interpreter once, follow the [application-specific gruby build](https://github.com/syumai/go-ruby#build-an-application-specific-gruby).
The exact lockfile is inside this example. Extract it from this directory with

```sh
tar -xOzf guest.tar.gz .cache/oss-guest/url/Gemfile.lock > /tmp/shortener.lock
```

Use that file as the `-lock` argument. For the linked instructions' output
directory, install the result with

```sh
mkdir -p "$HOME/.local/bin"
install -m 755 /tmp/ruby-app/current/go-ruby/bin/gruby "$HOME/.local/bin/gruby-shortener"
```

Once installed on PATH, the following steps work offline in this directory.

## Build

```sh
make build
```

This prepares a fresh `.local/` tree from the application and the bundled
Ruby dependencies in `guest.tar.gz`. Repeat after editing the source.
Keep persistent data outside `.local/`. Use `make clean` to remove it.

## Run

```sh
make run
```

The launcher starts `gruby serve` at http://127.0.0.1:9292. Use
`make run ADDR=127.0.0.1:9293` for another port. Stop with Ctrl-C.

For persistent storage use `mkdir -p data && make run DATA_DIR="$PWD/data"`.

## Test

After building, run the HTTP tests with Python 3.10+ (standard library).

```sh
make test
```

The test loads the native features, runs the four upstream test files
and checks the production HTTP API across a restart.

The guest archive contains the upstream source and tests, with encrypted
credentials omitted. The original Gemfile and Gemfile.lock are verified
before and after the run. The offline profile excludes development and
test groups from Bundler activation (70 specs), omits Brakeman and
bundler-audit, and keeps the Ruby sources needed to test native features.
Only UTC timezone data is included.

## Try the API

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
above when testing. Use a dedicated directory and one writer. Omit DATA_DIR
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

The [build script](native.sh) compiles the locked source versions of
sqlite3, json (parser and generator), bigdecimal, date, msgpack, erb, prism,
websocket-driver, racc, bootsnap, puma, debug and rbs. The sqlite3 2.9.6
source archive has its own pinned SHA-256 because the upstream checksums
cover platform packages only. Tests check the embedded SQLite 3.53.2 engine
with a SQL query. The test prints all 13 versions.

Three native dependencies remain unsupported here. io-console needs terminal
support, nio4r relies on libev, and Nokogiri requires additional parser
libraries. This application uses the existing HTML adapter and does not
exercise a full Nokogiri DOM. Puma is built without SSL.

Go serves HTTP. The host skips Puma and debugger auto-loading, disables
Bootsnap caching and connection reaping, and uses lazy loading in production
to avoid unused WebSocket dependencies. Tests run serially.
