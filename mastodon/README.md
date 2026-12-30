# Mastodon in one gruby executable

Build a local, read-only [Mastodon v5.0.4](https://github.com/mastodon/mastodon/tree/v5.0.4)
instance. Open Explore, select the post by `@gruby`, and follow the
conversation to see the reply. Both records come from [seed.sql](seed.sql).

The server runs Mastodon's Rails application and controllers on CRuby
4.1.0 (wasm32-wasi). It serves the upstream Vite build, renders Mastodon's
Haml templates and uses Active Record to query a bundled SQLite database.
Only the `server` executable is needed at runtime. There is no host Ruby,
Node, Redis, PostgreSQL, container or separate assets directory to start.

## Build

Run all commands from this directory. The build downloads pinned source
archives, gems, Yarn packages and license notices. Use Go 1.27.5+, Python
3.12+, curl, make, Node.js 24 with Corepack, and a build-time Ruby with
Prism (tested with Ruby 4.1.0). Corepack uses the project's Yarn 4.19.0.
If your system Ruby is older, set `RUBY` to the absolute path of a suitable
Ruby executable before building.

```sh
go install github.com/syumai/go-ruby/cmd/gruby@v0.1.0
export PATH="$(go env GOPATH)/bin:$PATH"
ruby -rprism -e 'puts RUBY_DESCRIPTION'
corepack --version
make build
```

The output is `./server`. The build also writes `.local/notices.txt`.
Use `make clean` to remove the generated files and the server.

## Run

```sh
./server
```

Wait for the listening address. Cold startup can take about a minute.
Open [Explore](http://localhost:9292/), [the demo post](http://localhost:9292/@gruby/1)
or [the public timeline API](http://localhost:9292/api/v1/timelines/public).
The public origin is configured for localhost on port 9292. Keep the
server on loopback. Stop with Ctrl-C.

```sh
curl -fsS http://localhost:9292/health
curl -fsS http://localhost:9292/api/v2/instance
curl -fsS http://localhost:9292/api/v1/statuses/1/context
```

## Verify

Stop any running demo first. The HTTP test copies only the binary to a
fresh directory, clears PATH, starts a worker on an ephemeral port and
checks the rendered initial state, assets, NodeInfo discovery, OAuth
metadata, APIs, post and reply relationships, and rejected writes.

```sh
make test
```

For the optional end-to-end test, install Chromium and Playwright locally.
This also runs the HTTP checks. It uses port 9292 and blocks browser requests
to other origins. Chromium must render the post on Explore and the reply
on the conversation page.

```sh
npm install --prefix .local/browser --no-save playwright@1.66.1
.local/browser/node_modules/.bin/playwright install chromium
NODE_PATH="$PWD/.local/browser/node_modules" make test-browser
```

## Scope and adaptations

This is a packaging and public web UI example. It accepts GET and HEAD.
Do not enter credentials. Sign-in, registration, posting, persistent data,
federation, background workers, streaming, mail and media processing are
outside the demo. Only the routes exercised by the tests are verified.
The full Mastodon test suite requires the upstream service environment.

- [prepare.py](prepare.py) verifies Mastodon and webpush archives and
  checks the versions in [gems.txt](gems.txt) against the bundled upstream
  Gemfile.lock. The original Gemfile and lock are preserved. Upstream
  targets Ruby 4.0.10 and Bundler 4.1.1. The demo boots with
  [Gemfile.gruby](Gemfile.gruby) and [boot.rb](boot.rb), using gruby's
  adapters and a selected set of initializers. Some native gems are
  present as source packages only. Bootsnap and Terrapin's fcntl patch
  are omitted from the staged boot path.
- [compile.rb](compile.rb) runs the locked Haml compiler with native Prism
  at build time. Action View executes the resulting Ruby templates at
  request time. The login layout uses the packaged Vite wordmark.
- [schema.py](schema.py) derives 123 SQLite tables and two views from
  Mastodon's Rails schema. It adapts PostgreSQL types and omits secondary
  indexes and foreign keys. The staging script translates the terms date
  comparison and recursive conversation queries for SQLite.
- [production.rb](production.rb) selects memory caching and local HTTP.
  [activity.rb](activity.rb) uses local counters and sets for activity
  metrics. Elasticsearch indexing is disabled. Secrets are generated in
  the guest at startup. A single worker owns the demo state.

## Notices

```sh
./server licenses -strict > .local/notices.txt
```

Mastodon includes its [AGPLv3 license](https://github.com/mastodon/mastodon/blob/v5.0.4/LICENSE).
The MIT license here covers the example's original build and integration
code. The generated application includes third-party code and changes to
Mastodon. Keep the matching sources, build scripts and changes available.
Review [go-ruby distribution notes](https://github.com/syumai/go-ruby/blob/v0.1.0/DISTRIBUTION.md)
and the individual application and asset licenses before distributing
or hosting a modified build. The notice scan includes a superset of
frontend packages and cannot determine license compatibility. No generated
binary or upstream archive is published with this example.
