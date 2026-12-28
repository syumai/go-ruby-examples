# go-ruby examples

**[Distribution and third-party licenses](DISTRIBUTION.md)**

Review the MySQL driver source requirements and the URL shortener’s restricted development dependencies before packaging. The project’s [MIT license](LICENSE) covers its original code.

Serve a Ruby application from Go with CRuby 4.1.0. Each framework has a
separate directory and a standard Rack entry point.

| Application | Entry point | What it exercises |
| --- | --- | --- |
| Rack 3.2.9 | [rack/config.ru](rack/config.ru) | A callable Rack application |
| Roda 3.111.0 | [roda/config.ru](roda/config.ru) | Routing, JSON and POST bodies |
| Sinatra 4.2.2 | [sinatra/config.ru](sinatra/config.ru) | A modular application |
| Rails 8.1.4.1 | [rails/config.ru](rails/config.ru) | [Coffee inventory](rails/README.md) with ERB, Turbo Frames, Stimulus and SQLite3 |

## Build one example

Copy any example directory and work inside it. Install Go 1.26+, GNU Make
and [gruby](https://github.com/syumai/go-ruby#the-gruby-command).
The URL shortener uses the [lockfile-specific build](rails-url-shortener/).
No system Ruby is needed.

```sh
go install github.com/syumai/go-ruby/cmd/gruby@latest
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
* [Sinatra databases](sinatra/databases/) uses embedded SQLite. The optional
  `make integration` target exercises PostgreSQL and MySQL through Docker.
* [Libraries](libraries/) builds a CLI named `examples`. Run `./examples storage.rb` to select one script.
* [Rails URL Shortener](rails-url-shortener/) includes the upstream app,
  tests and frozen lockfile.

### Test

Run `make test` after building. Web tests use Python 3.10+ and make HTTP
requests on loopback. `make clean` removes the prepared files.

## Maintainer workflow

The remaining commands run from the repository root. They rebuild dependencies
from upstream and run broader compatibility suites. After warming the build caches, run
`python3 tools/check_offline.py` to build each example offline, move just its
binary into an empty directory, run with an empty PATH and test the application.

### External Rails application

Prepare the sibling ruby-wasm SDK with `make -C ../ruby-wasm wasm`.
Run `make shortener-test` to execute the complete application suite of
[Rodzman’s Rails URL Shortener](rails-url-shortener/README.md), exercise its
HTTP API and check click statistics after restarting. These tests are
separate from the framework selections below.

### Shared server

Use Go 1.26 or newer (tested with 1.27.5), Python 3.10+, Make and two sibling
checkouts. The first Go build compiles the translated Ruby interpreter and
can take several minutes. The pre-generated sources are in go-ruby.

```sh
gh repo clone syumai/go-ruby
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

Run `make libraries` to execute all seven files with gruby. The pinned packages
in [gems.txt](gems.txt) include transitive and test dependencies. Preparation
checks SHA-256 before unpacking Ruby sources and data.

* [Application code](libraries/application.rb) uses Active Support, I18n,
  Zeitwerk, Hashie and Sequel's mock adapter for SQL generation.
* [Validation](libraries/validation.rb) uses Active Model 8.1.4.1.
* [Data](libraries/data.rb) covers JSON, CSV, YAML, TOML, XML and compression.
* [Storage](libraries/storage.rb) stores binary MessagePack data in a SQLite transaction.
* [Web](libraries/web.rb) covers routing, URI handling, JWT HS256 and Rack::Test.
* [Templates](libraries/templates.rb) includes ERB, Liquid, Mustache and Markdown.
* [Tools](libraries/tools.rb) includes CLI output and RSpec expectations.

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
  for assertion counts and omissions. Coverage is partial.
* `make verify` runs all three checks. Set GRUBY to override the test executable.
* `make bench` measures warm requests via httptest, including request creation
  and response checks. Each of three runs times 20 requests after warm-up.
  [HTTP results](results/http.txt) exclude VM setup and network I/O.
  See [runtime comparisons](https://github.com/syumai/go-ruby/tree/main/bench)
  for startup and evaluation latency.

### Results on Apple M2 Pro

The [go-ruby build](https://github.com/syumai/go-ruby/commit/e4e2b4c) passed four
HTTP app tests, a Rails restart test and seven library scripts. Across 21 upstream groups,
5,432 invocations reported 26,783 assertions, zero failures, zero errors and
15 omissions or skips. The eight Rails groups accounted for 3,444 runs,
9,653 assertions and 0 skips.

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
aggregate functions and result sets. Upstream skips five oversized-string
tests on 32-bit targets, three GC compaction cases and two fork-dependent
checks. The thread adapter runs cooperatively. These tests do not establish
parallel access or cross-process locking semantics.

See [Rails verification](rails/README.md#test) for the seven Rails component
selections and their compatibility helpers. The Rails suite uses unchanged
upstream assertions. It does not cover the entire Rails repository.

## Native extension compatibility

Use `make native-plan` to check source selection for 12 pinned upstream lockfiles.
Use `make native-compat` to cross-compile and test their supported extensions.
See the [test scope](compatibility/README.md) and [recorded results](results/native-compatibility.txt).

## Sinatra with two SQL databases

Run `make database-test` for the [HTTP integration test](sinatra/databases/README.md)
with disposable PostgreSQL and MySQL containers. Use `make database-native-test`
to run it with native bcrypt. See the [test results](results/database-extensions.txt).

## Export notices

After `make shortener`, use the matching application-specific gruby and
include the separately staged guest tree.

```sh
.cache/locked-sdk/current/go-ruby/bin/gruby licenses -root .cache/oss-guest > shortener-notices.txt
```

Inspect the REVIEW lines. Some gem archives omit notices. The scanner
does not clear the commercial restrictions or source requirements in
[DISTRIBUTION.md](DISTRIBUTION.md).
