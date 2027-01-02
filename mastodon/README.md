# Mastodon in one gruby executable

Build a local [Mastodon v5.0.4](https://github.com/mastodon/mastodon/tree/v5.0.4)
instance. Open Explore, select the post by `@gruby`, and follow the
conversation to see the reply. Both records come from [seed.sql](seed.sql).

The server runs Mastodon's Rails application and controllers on CRuby
4.1.0 (wasm64-wasi). It serves the upstream Vite build, renders Mastodon's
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
go install github.com/syumai/go-ruby/cmd/gruby@v0.2.0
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

Wait for the listening address. Cold startup and the first page render can each take several minutes. The worker can grow to 1 GiB.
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

## Local login, posting and federation

The default server accepts GET and HEAD. The write test chooses two
available loopback ports.

```sh
make test-federation
```

[federation.py](federation.py) starts two copies of the same executable in
empty directories with an empty PATH. Each gets its own SQLite database,
temporary password and Rails secrets. Both clients submit the Devise login
form with cookies and a CSRF token, read the OAuth token from the rendered
page and verify it with `/api/v1/accounts/verify_credentials`. Each sends a
public text post to `/api/v1/statuses`. The test checks unauthenticated posting,
idempotent retries, the remote account,
URI and text on the other server's public timeline, rejects an unauthenticated
inbox request, and checks worker completions through `/__jobs`.

Verified on macOS arm64 with Go 1.27.5 and gruby `v0.2.0`.
Both logins redirected with 302 and credential checks returned 200.
Each instance processed one inbound Create and one outbound distribution,
and ran DistributionWorker twice. Repeating a post with the same
Idempotency-Key returned the original status ID. Anonymous POST requests
to the status API and inbox returned 401. The read-only Chromium check
also passed on the same binary.

To keep two servers running for manual use, run the following in one shell.
Use a disposable password. Sign in at <http://localhost:9292/auth/sign_in>
with `gruby@example.invalid` and the printed password. Use separate browser
profiles for the two ports because localhost cookies are shared.

```sh
export MASTODON_DEMO_PASSWORD="$(openssl rand -hex 18)"
export GRUBY_INBOX_TOKEN="$(openssl rand -hex 32)"
printf '%s\n' "$MASTODON_DEMO_PASSWORD"
start_peer() {
  ADDR="127.0.0.1:$1" LOCAL_DOMAIN="localhost:$1" MASTODON_PEER="localhost:$2" \
    ./server -jobs 150 -inbox-port "$2" -env LOCAL_DOMAIN -env MASTODON_PEER \
      -env GRUBY_INBOX_TOKEN -env MASTODON_DEMO_PASSWORD
}
start_peer 9292 9293 &
start_peer 9293 9292 &
wait
```

Stop both servers when done. All messages, credentials and pending jobs
disappear when their process exits. For a single interactive instance use
`./server -jobs 150 -env MASTODON_DEMO_PASSWORD` after exporting the password.

## Scope and adaptations

This is a loopback exercise with trusted peers. Keep both processes local.
The verified write paths are form login and public plain text posts via
the API. Registration, persistent storage, streaming, mail, link previews,
uploads and the full signed-in browser experience are outside this test.
The full Mastodon test suite requires its upstream service environment.

- [local.rb](local.rb) connects Sidekiq's client to a bounded, in-process
  WASI job queue. MockRedis is pinned separately in [profile.txt](profile.txt).
  The server polls one job per interval, sharing a single VM with requests.
  Jobs run Mastodon's worker classes without a separate Sidekiq daemon.
  There is no durable queue or equivalent of Sidekiq's retry middleware.
- The two peers are provisioned at startup. After the distribution worker
  runs, Mastodon's CreateNote serializer produces an ActivityPub Create.
  The host posts it to the fixed loopback inbox. The receiving adapter
  validates the shared bearer token, actor, URI and public Note shape,
  skips fetching reply collections, and hands the activity to Mastodon's
  processing worker. This local transport uses neither public discovery
  nor HTTP signatures. It cannot federate with Internet servers.
- The build checks every original file in Mastodon's `app`, `lib` and
  `config` against the pinned source, including the original Haml templates.
  Runtime adaptations live in this example and the generated profile.
- [prepare.py](prepare.py) verifies Mastodon and webpush archives and
  checks the versions in [gems.txt](gems.txt) against the bundled upstream
  Gemfile.lock. The original Gemfile and lock are preserved. Upstream
  targets Ruby 4.0.10 and Bundler 4.1.1. The demo boots with
  [Gemfile.gruby](Gemfile.gruby) and [boot.rb](boot.rb), using gruby's
  adapters and a selected set of initializers. The installer collects
  Devise engine files, Sidekiq web resources and RDF version metadata. Some native gems are
  present as source packages only. The profile disables Bootsnap
  and exposes no native pipe operations to Terrapin.
- [compile.rb](compile.rb) runs the locked Haml compiler with native Prism
  at build time. Action View executes the resulting Ruby templates at
  request time. The login layout uses the packaged Vite wordmark.
- [schema.py](schema.py) derives 123 SQLite tables and two views from
  Mastodon's Rails schema. It adapts PostgreSQL types and keeps only the unique
  indexes needed for counters and status URIs. Foreign keys are omitted.
  [sqlite_profile.rb](sqlite_profile.rb) translates the terms date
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
code. The generated application includes third-party code and a custom
Mastodon runtime profile. Keep the matching sources, build scripts and changes available.
Review [go-ruby distribution notes](https://github.com/syumai/go-ruby/blob/v0.2.0/DISTRIBUTION.md)
and the individual application and asset licenses before distributing
or hosting a modified build. The notice scan includes a superset of
frontend packages and cannot determine license compatibility. No generated
binary or upstream archive is published with this example.
