# 豆ノート · Rails 8.1.4.1 on CRuby 4.1.0

A coffee inventory with Japanese, server-rendered [ERB views](app/views/beans).
Rails handles navigation, forms, validation, CSRF protection and flash messages.
Turbo Drive handles navigation and submissions. A Turbo Frame updates the
shelf, totals and filters while preserving the header. The [Stimulus controller](app/javascript/assets/application.js)
adjusts inventory in 15 g steps, estimates servings and counts memo characters.
The standard Rails forms and links still work with JavaScript disabled.

## Build

Use Go 1.26+, GNU Make and [gruby](https://github.com/syumai/go-ruby#build-a-standalone-binary)
with support for installing gem JavaScript assets. Update older gruby builds
before running these commands here.

```sh
make build
```

gruby downloads the versions in [gems.txt](gems.txt), checks their SHA-256
digests and compiles the application, dependencies and CRuby into `./server`.
The [asset rules](assets.mk) copy the browser modules from turbo-rails and
stimulus-rails into the embedded app. Rack serves them locally, without a CDN,
Node.js or a separate asset pipeline. Rebuild after source changes. Once the Go and gem caches are populated,
`GRUBY_OFFLINE=1 GOPROXY=off make build` works offline. Keep data outside
the temporary `.local/` directory. Run `make clean` to remove build outputs.

## Run

```sh
./server
```

Open [the shelf](http://127.0.0.1:9292/) in your browser. The first visit
shows three coffees. Filter by roast level or search by name. Click a bag
to see its notes, edit the remaining weight or delete it. Choose **＋ 豆を登録**
to add a coffee. Each filter updates the count and total weight.

Copy just `server` to another directory or machine with the same OS and
architecture. No gruby, Go, Ruby, gems or source tree are needed at runtime.
`make run` starts the existing binary. The default URL is http://127.0.0.1:9292.
Use `./server -addr 127.0.0.1:9293` for a different port. Stop with Ctrl-C.
Use `./server licenses` to print embedded notices.

## Other endpoints

The existing JSON product API uses a separate table. Requests to
`/?name=Ruby` still return the greeting JSON. To try the greeting view,
the cookie counter and the API from another shell, run

```sh
url=http://127.0.0.1:9292
curl "$url/hello/Ruby"
jar=$(mktemp)
curl -c "$jar" "$url/visits"
curl -b "$jar" "$url/visits"
curl -H 'Content-Type: application/json' -d '{"product":{"name":"Coffee"}}' "$url/products"
curl "$url/products/1"
```

The launcher runs config.ru through Rack.
The application boots through bundler/setup, rails/all and Bundler.require.
The launcher sets RAILS_ENV to production. The app generates a random SECRET_KEY_BASE
unless one is supplied. Use a stable secret if sessions must survive restarts.
SQLite is linked into Ruby. The schema initializer creates the products table
in the guest filesystem. By default each handler starts from a fresh snapshot
and loses its writes on close. The sample disables background connection reaping and
image variants and uses SQLite's delete journal mode.

## Keep data across restarts

The three sample beans are inserted only when the beans table is created.
Existing product databases get the new table without changing their rows.
With persistent storage, deleted samples stay deleted on restart.

Use a dedicated directory outside the application source tree. The host
mounts it read-write at /data and sets RAILS_DATABASE to
/data/production.sqlite3. Start only one writer per database.

```sh
mkdir -p -m 700 "$HOME/.local/share/gruby-store"
export SECRET_KEY_BASE="$(openssl rand -hex 64)"
./server -data-dir "$HOME/.local/share/gruby-store"
```

To restart, repeat just the last command in the same shell. Reusing the
secret lets Rails read existing cookies. Changing the secret invalidates
cookies while leaving the database intact.

```sh
curl "$url/products"
curl -X PATCH -H 'Content-Type: application/json' -d '{"product":{"name":"Tea"}}' "$url/products/1"
curl -X DELETE "$url/products/1"
```

## Test

After building, run the HTTP tests with Python 3.10+ (standard library).

```sh
make test
```

For optional mobile browser coverage, install Playwright and its Chromium
browser in a development environment with Node.js, then run

```sh
make test-browser
```

This starts the built server on an ephemeral port and checks frame navigation,
Stimulus controls, validation and CRUD without contacting external services.

## Scope

`make test` submits the actual ERB forms with cookies and authenticity tokens,
checks filtering, escaping and invalid submissions, then restarts the server
to verify SQLite changes. It also covers the JSON endpoints and sessions. The vendor tree contains a fixed set of gems and
minimal Bundler and Rails specifications. The HTML adapters implement a
subset of Nokogiri and Rails sanitization. Use trusted local inputs. Native
threads, arbitrary dynamic extensions and sockets are unavailable.
