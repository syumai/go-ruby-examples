# go-ruby examples

Serve a Ruby application from Go with CRuby 4.1.0. Each framework has a
separate directory and a standard Rack entry point.

| Application | Entry point | What it exercises |
| --- | --- | --- |
| Rack 3.2.9 | [rack/config.ru](rack/config.ru) | A callable Rack application |
| Roda 3.111.0 | [roda/config.ru](roda/config.ru) | Routing, JSON and POST bodies |
| Sinatra 4.2.2 | [sinatra/config.ru](sinatra/config.ru) | A modular application |

## Run

Use Go 1.25 or newer (tested with 1.27.5), Python 3.10+, Make and two sibling
checkouts. The first Go build compiles the translated Ruby interpreter and
can take several minutes. The pre-generated sources are in go-ruby.

```sh
gh repo clone syumai/go-ruby
gh repo clone syumai/go-ruby-examples
cd go-ruby-examples
make build
bin/serve roda
```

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

Run `make libraries` to execute all six files with gruby. The pinned packages
in [gems.txt](gems.txt) include transitive and test dependencies. Preparation
checks SHA-256 before unpacking Ruby sources and data.

* [Application code](libraries/application.rb) uses Active Support, I18n,
  Zeitwerk, Hashie and Sequel's mock adapter for SQL generation.
* [Validation](libraries/validation.rb) uses Active Model 8.1.4.1.
* [Data](libraries/data.rb) covers JSON, CSV, YAML, TOML, XML and compression.
* [Web](libraries/web.rb) covers routing, URI handling, JWT HS256 and Rack::Test.
* [Templates](libraries/templates.rb) includes ERB, Liquid, Mustache and Markdown.
* [Tools](libraries/tools.rb) includes CLI output and RSpec expectations.

## Verification and measurements

* `make test` checks repeated HTTP requests and response bodies in Go.
* `make suites` runs [selected upstream files](app/suites.rb) with gruby.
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

The [go-ruby revision used here](https://github.com/syumai/go-ruby/commit/de8d659)
passed the three HTTP integration cases and six library scripts. The 12
upstream groups reported 1,772 test invocations, 16,665 assertions, zero
failures, zero errors and six omissions or skips.

| Application | Median of three warm GET benchmarks | Go allocations per request |
| --- | ---: | ---: |
| Rack | 180 µs | 59 |
| Roda | 196 µs | 61 |
| Sinatra | 343 µs | 89 |

The [raw results](results/http.txt) include Go request construction and
response validation. Allocations are measured on the Go heap.

### Known test limitations

Sinatra skips a test for a future change to helper precedence. The Set suite
omits five cases. Three are upstream conditions for GC compaction and the
source-tree prelude. The [Set adapter](app/set_support.rb) reports two more
omissions for per-process RSS and ObjectSpace.memsize_of. It executes the
embedded Ruby snippets in the Set VM on a fresh receiver and captures their
output. This preserves the assertions but cannot reproduce subprocess isolation.
