# go-ruby examples

**[Distribution and third-party licenses](DISTRIBUTION.md)**

Review the MySQL driver source requirements and the URL shortener’s restricted development dependencies before packaging. The project’s [MIT license](LICENSE) covers its original code.

Serve a Ruby application from Go with CRuby 4.1.0. Each framework has a
separate directory and a standard Rack entry point. The examples are tested
with [gruby v0.1.0](https://github.com/syumai/go-ruby/releases/tag/v0.1.0)
except for Mastodon, whose cooperative jobs require the newer revision below.

| Application | Entry point | What it exercises |
| --- | --- | --- |
| Rack 3.2.9 | [rack/config.ru](rack/config.ru) | A callable Rack application |
| Rack with native extensions | [rack/native/config.ru](rack/native/config.ru) | Wasm CRuby with bcrypt, ERB, fast_blank and websocket-driver |
| Roda 3.111.0 | [roda/config.ru](roda/config.ru) | Routing, JSON and POST bodies |
| Sinatra 4.2.2 | [sinatra/config.ru](sinatra/config.ru) | A modular application |
| Rails 8.1.4.1 | [rails/config.ru](rails/config.ru) | [Coffee inventory](rails/README.md) with ERB, Turbo Frames, Stimulus and SQLite3 |
| [Mastodon 5.0.4](mastodon/) | [mastodon/config.ru](mastodon/config.ru) | Explore UI, sign-in, posting and two local ActivityPub peers |

## Install gruby

```sh
go install github.com/syumai/go-ruby/cmd/gruby@latest
```

For Mastodon, install the tested build
with `go install github.com/syumai/go-ruby/cmd/gruby@958dbad5343d`.
Make sure the Go binary directory is on your PATH.

## Build one example

Copy an example directory and work inside it with Go 1.27.5+, GNU Make
and gruby. The six standard examples need no host Ruby or sibling checkouts.
The optional [native Rack example](rack/native/) also needs a C toolchain
and Ruby with mkmf to package extensions. Use `make build GRUBYNATIVE=load`
to switch from static linking to dynamic loading. Both builds keep CRuby
in Wasm and run the C extensions with host privileges.
The [URL shortener](rails-url-shortener/) requires a one-time custom Wasm build
for the versions in its upstream lockfile.
[Mastodon](mastodon/README.md) also needs Python 3.12+, curl, Ruby with
Prism and Node 24 with Corepack at build time. It fetches the pinned
application and frontend sources separately from the Go and gem caches.

```sh
make build
```

Rack, Roda and Sinatra use `gruby rack build` directly. gruby stages the
entry point and installs the checked gems automatically. The Rails examples
stage additional files and pass an explicit root.
The first build can download gems and Go dependencies. Set
`GRUBY_OFFLINE=1 GOPROXY=off` to require cached inputs.

## Run

```sh
./server
```

The executable includes the app, gems and CRuby. You can move it by itself
to a compatible machine. `make run` starts it without rebuilding.

* [Rack](rack/), [Roda](roda/), [Sinatra](sinatra/) and [Rails](rails/)
  serve HTTP at http://127.0.0.1:9292.
* [Rack with native extensions](rack/native/) reports the interpreter,
  extension mode and versions at http://127.0.0.1:9292/status.
* [Sinatra databases](sinatra/databases/) uses embedded SQLite. The optional
  `make integration` target exercises PostgreSQL and MySQL through Docker.
* [Libraries](libraries/) builds a CLI named `examples`. Run `./examples storage.rb` to select one script.
* [Rails URL Shortener](rails-url-shortener/) includes the upstream app,
  tests and frozen lockfile.
* [Mastodon](mastodon/) serves its upstream Rails and React UI at
  http://localhost:9292. Open the sample post to see the reply. This
  local preview runs without PostgreSQL, Redis or a separate asset server.
  Run `make test-federation` with the pinned gruby revision above to test
  login, posting and background delivery between two copies.

### Test

Run `make test` after building. Web tests use Python 3.10+ and make HTTP
requests on loopback. `make clean` removes the prepared files.

## Maintainer workflow

The remaining commands run from the repository root. They rebuild dependencies
from upstream and run broader compatibility suites. After warming the build caches, run
`python3 tools/check_offline.py` to build the standard examples offline, move just its
binary into an empty directory, verify its notices with `licenses -strict`
and run it with an empty PATH before the HTTP tests. This check uses Go 1.27.5 for
the embedded toolchain notices and uses the local locked runtime from `make runtime` or
`make shortener`, falling back to `gruby-shortener` on PATH.
Run `make check-examples` to cache the gems and test the six standard examples.
Run `make check-native` for the Rack SDK example in both link and load modes.
The standalone checks run with the Go proxy disabled after caching the gems.

### External Rails application

Prepare the sibling ruby-wasm SDK with `make -C ../ruby-wasm wasm`.
Run `make shortener-test` to execute the complete application suite of
[Rodzman’s Rails URL Shortener](rails-url-shortener/README.md), exercise its
HTTP API and check click statistics after restarting. These tests are
separate from the framework selections below.

### Shared server

Use Go 1.27.5 or newer, Python 3.10+, Make and gruby.
Go resolves the published go-ruby and rubywasm2go modules. The first build
can take several minutes.

```sh
gh repo clone syumai/go-ruby-examples
cd go-ruby-examples
make build
bin/serve roda
```

See [Rails setup and limitations](rails/README.md) for `bin/serve rails`.
Try these from another shell. Use `bin/serve rack` or `bin/serve sinatra`
for the same GET request on the other frameworks.

```sh
curl 'http://127.0.0.1:9292/?name=Ruby'
curl --data-binary 'hello' http://127.0.0.1:9292/echo
```

[main.go](main.go) passes a snapshot of app/ and the vendored gem load
paths to rack.New. To try your own trusted application, copy its sources
and config.ru into app/myapp, then run `bin/serve myapp`. Restart after
editing. One handler serializes requests and retains Ruby state. Use a
separate handler per tenant. Go owns the HTTP listener. The guest has no
native threads, external database drivers, sockets, TLS or dynamic C
extensions. See [go-ruby](https://github.com/syumai/go-ruby) for limits.

## Library examples

Run `make libraries` to execute all seven files with `gruby run libraries/main.rb`.
The [library pins](libraries/gems.txt) include transitive dependencies. Preparation
checks SHA-256 before unpacking Ruby sources and data.

* [Application code](libraries/lib/application.rb) uses Active Support, I18n,
  Zeitwerk, Hashie and Sequel's mock adapter for SQL generation.
* [Validation](libraries/lib/validation.rb) uses Active Model 8.1.4.1.
* [Data](libraries/lib/data.rb) covers JSON, CSV, YAML, TOML, XML and compression.
* [Storage](libraries/lib/storage.rb) stores binary MessagePack data in a SQLite transaction.
* [Web](libraries/lib/web.rb) covers routing, URI handling, JWT HS256 and Rack::Test.
* [Templates](libraries/lib/templates.rb) includes ERB, Liquid, Mustache and Markdown.
* [Tools](libraries/lib/tools.rb) includes CLI output and RSpec expectations.

## Verification and measurements

* `make test` checks repeated HTTP requests, CRUD and Rails handler restarts.
* `make restart` checks persistent SQLite storage and cookies across server
  processes with [the Rails sample](rails/README.md#keep-data-across-restarts).
* `make suites` runs [selected upstream files](app/suites.rb) and [Rails tests](app/rails_suites.rb) with gruby.
  [sources.txt](sources.txt) pins source releases. [cruby.txt](cruby.txt) pins the
  CRuby 4.1.0 tests for Forwardable, Set and StringScanner. Earlier gem tests
  expect different NameError quoting, Set inspection and scanner behavior. [jruby.txt](jruby.txt) pins three MRI tests from JRuby's
  repository. They overlap other suites and execute on CRuby. Each group
  runs in its own process with serial execution. See [results](results/README.md)
  for assertion counts and omissions. [The runner](suites.py) checks
  minimum run counts and maximum omission counts per group. Coverage is partial.
* `make verify` runs all three checks. Set GRUBY to override the test executable.
* `make bench` measures warm requests via httptest, including request creation
  and response checks. Each of three runs times 20 requests after warm-up.
  [HTTP results](results/http.txt) exclude VM setup and network I/O.
  See [runtime comparisons](https://github.com/syumai/go-ruby/tree/main/bench)
  for startup and evaluation latency.

### Results on Apple M2 Pro

The [selected upstream suites](results/README.md) recorded 5,583 tests
and 27,029 assertions across 22 groups, with 18 skips or omissions and no
failures or errors. The nine Rails groups accounted for 3,493 runs,
9,745 assertions and zero skips. The [separate RSpec checks](compatibility/README.md#upstream-gem-suites)
covered 39 bcrypt examples and 62 nio4r examples.

The warm GET measurements below used [the previous build](https://github.com/syumai/go-ruby/commit/995278b)
with guest storage in memory.

| Application | Median of three warm GET benchmarks | Go allocations per request |
| --- | ---: | ---: |
| Rack | 176 µs | 59 |
| Roda | 193 µs | 61 |
| Sinatra | 354 µs | 93 |
| Rails | 1,452 µs | 801 |

The [raw results](results/http.txt) include Go request construction and
response validation. Allocations are measured on the Go heap.

### Known test limitations

Sinatra skips a test for a future change to helper precedence. The Set suite
omits four cases. Three are upstream conditions for GC compaction and the
source-tree prelude. The [Set adapter](app/set_support.rb) reports one more
omission for per-process RSS. It executes the embedded Ruby snippets in the
Set VM on a fresh receiver and captures their output. This preserves the
assertions but cannot reproduce subprocess isolation.

The sqlite3 gem tests cover encoding, backups, collation, prepared statements,
aggregate functions, result sets, access modes, PRAGMAs and resource cleanup.
Upstream skips five oversized-string tests on 32-bit targets, six GC
compaction cases and two fork-dependent
checks. The thread adapter runs cooperatively. These tests do not establish
parallel access or cross-process locking semantics. The broader database
suite still needs transaction locking across connections, dynamic extension
loading and subprocess support for fault injection.

The [Rails runner](app/rails_suites.rb) includes Active Model secure password
tests using the embedded bcrypt extension. Each Active Model Railtie test
runs in its own gruby process. The harness handles isolation because WASI
cannot spawn Ruby. It checks that each selected method runs once and makes
assertions. Coverage is partial across seven Rails components.

## Native extension compatibility

Use `make native-plan` to check source selection for 12 pinned upstream lockfiles.
Use `make native-compat` to cross-compile and test their supported extensions.
See the [test scope](compatibility/README.md) and [recorded results](results/native-compatibility.txt).

## Sinatra with two SQL databases

Run `make database-test` for the [HTTP integration test](sinatra/databases/README.md)
with disposable PostgreSQL and MySQL containers. Standard gruby includes
native bcrypt. Use `make database-native-test` to rebuild it from the locked
gem with the SDK. See the [test results](results/database-extensions.txt).

## Export notices

After `make shortener`, use the matching application-specific gruby and
include the separately staged guest tree.

```sh
.cache/locked-sdk/current/go-ruby/bin/gruby licenses -root .cache/oss-guest > shortener-notices.txt
```

Inspect the REVIEW lines. Some gem archives omit notices. The scanner
does not clear the commercial restrictions or source requirements in
[DISTRIBUTION.md](DISTRIBUTION.md).
